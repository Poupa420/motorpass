/*
 * Capstone TPQI Diagnostic Station â€” Arduino Mega 2560 firmware
 * =============================================================
 *
 * Streams two lines on Serial (USB â†’ PC) at **250000 baud** (NOT 115200):
 *
 *   S,V,I_pzem,P,PF,HZ,RPM,T1,T2,T3,TAMB,SOUND,FLOW,FLOWPULSES     @ 5 Hz
 *   V,ax1,ay1,az1,ax2,ay2,az2                                      @ ~100 Hz
 *
 * No units are converted on the Arduino â€” raw values only. All corrections
 * (÷N loops, clamp calibration, RMS, band notes) happen on the PC.
 *
 * Peripherals & pin map:
 *   PZEM-004T v3 (100A CT)   Serial1 (RX1 pin 19, TX1 pin 18)      9600 baud
 *   MPU6050 @ 0x68 (SupportA) I2C â€” SDA 20, SCL 21   ONE MPU only (per D-17)
 *   MAX6675 × 3 (K-type)      SPI â€” SCK 52, SO 50; CS pins 7, 8, 9
 *   DHT22 (ambient)           digital pin  6                       (1-wire-ish)
 *   A3144 hall (RPM)          digital pin  2 (INT0 external interrupt)
 *   Flow YF-S201 pulse        digital pin  3 (INT1 external interrupt)
 *   MAX9814 mic (envelope)    analog  A0
 *   DS3231 RTC                I2C â€” 0x68 conflicts with MPU!  â†’   use software
 *                             address by adding a small logic offset (see NOTE)
 *   microSD SPI               CS pin 53 (Mega hardware SS)
 *
 *   NOTE â€” DS3231 shares I2C 0x68 with an MPU. Options:
 *     (a) Put DS3231 on the second I2C via I2C multiplexer (TCA9548).
 *     (b) Drop DS3231 from Arduino and rely on the PC KKTC anchor (COWORK §3).
 *        This firmware uses (b) â€” RTC support commented out.
 *
 * Libraries used (Arduino Library Manager):
 *   MPU6050 by Electronic Cats               (or I2Cdevlib MPU6050)
 *   PZEM004Tv30 by Jakub Mandula             https://github.com/mandulaj/PZEM-004T-v30
 *   max6675 library by Adafruit               (#include <max6675.h>)
 *   DHT sensor library by Adafruit
 *
 * COMPILING: Board = Arduino Mega 2560; Programmer = AVRISP mkII; port = your COM.
 */

#include <Wire.h>
#include <SPI.h>
#include <MPU6050.h>
#include <PZEM004Tv30.h>
#include <max6675.h>
#include <DHT.h>
#include <INA226_WE.h>       // https://github.com/wollewald/INA226_WE (Arduino Library Manager)

// â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€ configuration â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
#define SERIAL_BAUD          250000UL      // COWORK §3 â€” NOT 115200
#define PZEM_RX_PIN          19            // Serial1 RX
#define PZEM_TX_PIN          18            // Serial1 TX
#define PIN_HALL             2             // INT0
#define PIN_FLOW             3             // INT1
#define PIN_TC1_CS           7
#define PIN_TC2_CS           8
#define PIN_TC3_CS           9
#define PIN_DHT              6
#define PIN_MIC              A0

// D-17: single MPU on Support-A only (thick vibration pads + heavy rig make
// the leg-baseline MPU redundant).  AD0 is left floating so the default 0x68
// address is used.
#define MPU_ADDR_MOUNT       0x68          // Support-A motor mount (was 0x69)
#define INA226_I2C_ADDR      0x40          // INA226 default (A0=A1=GND)

#define PIN_SSR_MOTOR        22            // SSR-25DA control (motor mains)
#define PIN_RELAY_TEST       23            // 5V relay (INA226 test-circuit isolation)

#define SLOW_INTERVAL_MS     200           //  5 Hz
#define VIB_INTERVAL_MS      10            // 100 Hz
#define FLOW_K_PULSES_PER_L  450UL         // YF-S201 typical (tune per unit)
#define RPM_PULSES_PER_REV   1             // one magnet on shaft

// â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€ globals â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
MPU6050        mpuMount(MPU_ADDR_MOUNT);
PZEM004Tv30    pzem(Serial1);              // pin 19/18
// MAX6675 library ctor: MAX6675(SCK, CS, SO)
MAX6675        tc1(52, PIN_TC1_CS, 50);
MAX6675        tc2(52, PIN_TC2_CS, 50);
MAX6675        tc3(52, PIN_TC3_CS, 50);
DHT            dht(PIN_DHT, DHT22);
INA226_WE      ina226(INA226_I2C_ADDR);
bool           g_ina226_ok = false;

volatile unsigned long g_hall_pulses = 0;
volatile unsigned long g_flow_pulses = 0;
unsigned long          g_last_slow_ms = 0;
unsigned long          g_last_vib_ms  = 0;
unsigned long          g_last_rpm_ms  = 0;
unsigned long          g_last_hall    = 0;

void ISR_hall() { g_hall_pulses++; }
void ISR_flow() { g_flow_pulses++; }

// â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€ setup â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
void setup() {
    Serial.begin(SERIAL_BAUD);
    Serial1.begin(9600);                   // PZEM
    Wire.begin();
    delay(100);

    Serial.println(F("Checking I2C bus..."));

    dht.begin();

    // Single MPU on the Support-A mount (per D-17).
    Serial.println(F("Checking MPU6050..."));
    mpuMount.initialize();
    if (mpuMount.testConnection()) {
        Serial.println(F("MPU6050 OK"));
    } else {
        Serial.println(F("ERROR: MPU6050 NOT FOUND"));
    }
    // ±2 g full-scale (default) is fine for a bench pump motor.

    // INA226 â€” for automated winding-R measurement.  Detects presence gracefully
    // so an operator who hasn't wired it in yet still gets zeros (not crashes).
    Serial.println(F("Checking INA226..."));
    if (ina226.init()) {
        Serial.println(F("INA226 OK"));
        ina226.setResistorRange(0.1,2.0);
        ina226.setAverage(INA226_AVERAGE_16);
        g_ina226_ok=true;
    } else {
        Serial.println(F("ERROR: INA226 NOT FOUND"));
    }

    Serial.println(F("Scanning I2C..."));
    byte found=0;
    for(byte address=1;address<127;address++){
        Wire.beginTransmission(address);
        if(Wire.endTransmission()==0){
            Serial.print(F("Found device at 0x"));
            if(address<16) Serial.print('0');
            Serial.println(address,HEX);
            found++;
        }
    }
    if(found==0) Serial.println(F("NO I2C DEVICES FOUND"));

    // MAX6675 modules â€” no begin() needed, just readCelsius() below

    pinMode(PIN_HALL, INPUT_PULLUP);
    pinMode(PIN_FLOW, INPUT_PULLUP);
    attachInterrupt(digitalPinToInterrupt(PIN_HALL), ISR_hall, RISING);
    attachInterrupt(digitalPinToInterrupt(PIN_FLOW), ISR_flow, RISING);

    // SSR + 5V relay start OFF (safety default â€” everything de-energised).
    // SSR-25DA is active-HIGH: LOW = motor mains disconnected.
    // 5V relay board on this project is active-LOW: HIGH = de-energised.
    pinMode(PIN_SSR_MOTOR, OUTPUT);
    digitalWrite(PIN_SSR_MOTOR, LOW);
    pinMode(PIN_RELAY_TEST, OUTPUT);
    digitalWrite(PIN_RELAY_TEST, HIGH);

    // let MAX6675 warm up
    delay(500);

    // one-shot banner so the PC can confirm the correct baud
    Serial.println(F("# Capstone rig ready @ 250000 baud"));
}

// â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€ command channel (PC â†’ Arduino) â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
// Very small ASCII protocol so the app can flip the SSR and the 5V relay:
//   M1  â†’ energise motor mains (SSR ON)
//   M0  â†’ de-energise motor mains (SSR OFF)
//   R1  â†’ close the INA226 test relay (connect winding to test circuit)
//   R0  â†’ open the INA226 test relay (isolate)
// Each command ends with '\n'. Firmware echoes ACK/NAK for the app to log.
static void handleCommand(const char *cmd) {
    if (!cmd[0]) return;
    if      (!strcmp(cmd, "M1")) { digitalWrite(PIN_SSR_MOTOR, HIGH); Serial.println(F("# ACK M1")); }
    else if (!strcmp(cmd, "M0")) { digitalWrite(PIN_SSR_MOTOR, LOW);  Serial.println(F("# ACK M0")); }
    else if (!strcmp(cmd, "R1")) { digitalWrite(PIN_RELAY_TEST, LOW); Serial.println(F("# ACK R1")); }
    else if (!strcmp(cmd, "R0")) { digitalWrite(PIN_RELAY_TEST, HIGH);Serial.println(F("# ACK R0")); }
    else                          { Serial.print(F("# NAK ")); Serial.println(cmd); }
}

static void pollCommands() {
    static char buf[16];
    static uint8_t idx = 0;
    while (Serial.available()) {
        char c = (char)Serial.read();
        if (c == '\n' || c == '\r') {
            buf[idx] = 0;
            if (idx > 0) handleCommand(buf);
            idx = 0;
        } else if (idx < sizeof(buf) - 1) {
            buf[idx++] = c;
        }
    }
}

// â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€ loop â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
void loop() {
    pollCommands();
    unsigned long now = millis();

    // vibration stream â€” single MPU (D-17).  Legacy 6-field format kept for
    // PC-side compatibility: leg fields are zeros.
    if (now - g_last_vib_ms >= VIB_INTERVAL_MS) {
        g_last_vib_ms = now;
        int16_t ax, ay, az, gx, gy, gz;
        mpuMount.getMotion6(&ax, &ay, &az, &gx, &gy, &gz);
        // raw ADC counts â†’ g (±2 g range = 16384 counts/g)
        Serial.print('V');
        Serial.print(",0.0000,0.0000,0.0000");          // former leg fields
        Serial.print(','); Serial.print(ax / 16384.0, 4);
        Serial.print(','); Serial.print(ay / 16384.0, 4);
        Serial.print(','); Serial.println(az / 16384.0, 4);
    }

    // slow stream
    if (now - g_last_slow_ms >= SLOW_INTERVAL_MS) {
        unsigned long dt_ms = now - g_last_slow_ms;
        g_last_slow_ms = now;

        float V   = pzem.voltage();     if (isnan(V))   V   = 0.0f;
        float I   = pzem.current();     if (isnan(I))   I   = 0.0f;
        float P   = pzem.power();       if (isnan(P))   P   = 0.0f;
        float PF  = pzem.pf();          if (isnan(PF))  PF  = 0.0f;
        float HZ  = pzem.frequency();   if (isnan(HZ))  HZ  = 0.0f;

        // RPM from hall pulses over dt_ms
        noInterrupts();
        unsigned long pulses = g_hall_pulses - g_last_hall;
        g_last_hall = g_hall_pulses;
        unsigned long flow_p = g_flow_pulses;
        interrupts();
        float RPM = (pulses * 60000.0f) / ((float) dt_ms * RPM_PULSES_PER_REV);

        // MAX6675.readCelsius() returns NAN on fault
        float T1 = tc1.readCelsius();  if (isnan(T1)) T1 = 0.0f;
        float T2 = tc2.readCelsius();  if (isnan(T2)) T2 = 0.0f;
        float T3 = tc3.readCelsius();  if (isnan(T3)) T3 = 0.0f;
        float TAMB = dht.readTemperature();
        if (isnan(TAMB)) TAMB = 25.0f;

        int mic_raw = analogRead(PIN_MIC);

        // L/min = pulses per second / (K_pulses_per_L / 60)
        float FLOW = (pulses > 0 && dt_ms > 0)
                     ? (flow_p * 1000.0f / dt_ms) * 60.0f / FLOW_K_PULSES_PER_L
                     : 0.0f;

        // INA226 (auto winding-R) â€” zeros if the operator hasn't wired it
        float v_ina = 0.0f;  float i_ina = 0.0f;
        if (g_ina226_ok) {
            ina226.readAndClearFlags();
            v_ina = ina226.getBusVoltage_V();      // V across winding
            i_ina = ina226.getCurrent_A();         // A through winding
            if (isnan(v_ina)) v_ina = 0.0f;
            if (isnan(i_ina)) i_ina = 0.0f;
        }

        Serial.print('S');
        Serial.print(','); Serial.print(V,   2);
        Serial.print(','); Serial.print(I,   3);
        Serial.print(','); Serial.print(P,   2);
        Serial.print(','); Serial.print(PF,  3);
        Serial.print(','); Serial.print(HZ,  2);
        Serial.print(','); Serial.print(RPM, 1);
        Serial.print(','); Serial.print(T1,  2);
        Serial.print(','); Serial.print(T2,  2);
        Serial.print(','); Serial.print(T3,  2);
        Serial.print(','); Serial.print(TAMB,2);
        Serial.print(','); Serial.print(mic_raw);
        Serial.print(','); Serial.print(FLOW,2);
        Serial.print(','); Serial.print(flow_p);
        Serial.print(','); Serial.print(v_ina, 4);       // INA226 V (0 if not wired)
        Serial.print(','); Serial.println(i_ina, 4);     // INA226 I (0 if not wired)
    }
}
