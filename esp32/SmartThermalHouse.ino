#include <WiFi.h>
#include <HTTPClient.h>
#include <ArduinoJson.h>
#include <OneWire.h>
#include <DallasTemperature.h>
#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

// Wi-Fi va API manzilini o'zingizning tarmoq IP manzilingizga moslang.
const char* WIFI_NAME = "WIFI_NOMI";
const char* WIFI_PASS = "WIFI_PAROLI";
const char* API_HOST = "http://192.168.1.10:8000";
constexpr int ONE_WIRE_PIN=4, RELAY_PIN=26, LED_PIN=2;
constexpr bool RELAY_ACTIVE_LOW=true;
OneWire oneWire(ONE_WIRE_PIN); DallasTemperature sensors(&oneWire);
Adafruit_SSD1306 display(128,64,&Wire,-1);
DeviceAddress addr[4]; bool sensorOk[4]={false,false,false,false}; bool heater[3]={false,false,false};
unsigned long lastSend=0,lastControl=0; float tempC[4]={NAN,NAN,NAN,NAN};
void relayWrite(bool on){digitalWrite(RELAY_PIN,(on^RELAY_ACTIVE_LOW)?HIGH:LOW);digitalWrite(LED_PIN,on?HIGH:LOW);}
void displayState(const char* mode){display.clearDisplay();display.setTextColor(SSD1306_WHITE);display.setTextSize(1);display.setCursor(0,0);display.println("SMART THERMAL HOUSE");display.println(mode);for(int i=0;i<4;i++){display.print(i<3?"Xona ":"Tashqi ");display.print(i<3?i+1:0);display.print(": ");if(sensorOk[i]){display.print(tempC[i],1);display.println(" C");}else display.println("XATO");}display.display();}
bool readSensors(){sensors.requestTemperatures();bool ok=true;for(int i=0;i<4;i++){float v=sensors.getTempC(addr[i]);sensorOk[i]=v!=DEVICE_DISCONNECTED_C&&v>=-30&&v<=60;tempC[i]=sensorOk[i]?v:NAN;if(!sensorOk[i])ok=false;}return ok;}
void sendTelemetry(){if(WiFi.status()!=WL_CONNECTED)return;HTTPClient http;http.begin(String(API_HOST)+"/api/telemetry");http.addHeader("Content-Type","application/json");StaticJsonDocument<256> doc;JsonArray rooms=doc.createNestedArray("rooms");for(int i=0;i<3;i++)rooms.add(tempC[i]);doc["outside"]=tempC[3];String body;serializeJson(doc,body);int code=http.POST(body);if(code<200||code>=300)Serial.printf("Telemetry HTTP xatosi: %d\n",code);http.end();}
void getControl(){if(WiFi.status()!=WL_CONNECTED){for(int i=0;i<3;i++)heater[i]=false;return;}HTTPClient http;http.begin(String(API_HOST)+"/api/status");int code=http.GET();if(code==200){DynamicJsonDocument doc(1024);if(!deserializeJson(doc,http.getString())){JsonArray a=doc["heaters"].as<JsonArray>();for(int i=0;i<3&&i<a.size();i++)heater[i]=a[i].as<bool>();}else for(int i=0;i<3;i++)heater[i]=false;}else{for(int i=0;i<3;i++)heater[i]=false;Serial.printf("Boshqaruv HTTP xatosi: %d\n",code);}http.end();}
void setup(){Serial.begin(115200);pinMode(RELAY_PIN,OUTPUT);pinMode(LED_PIN,OUTPUT);relayWrite(false);Wire.begin(21,22);display.begin(SSD1306_SWITCHCAPVCC,0x3C);displayState("Ishga tushmoqda");sensors.begin();if(sensors.getDeviceCount()<4){Serial.printf("XATO: 4 sensor kerak, topildi: %d\n",sensors.getDeviceCount());displayState("Sensorlar yetarli emas");while(true){relayWrite(false);delay(1000);}}
// Sensorlar topilgan tartibda: 1-3 xonalar, 4-tashqi. Amaliy yig'ishda ROM IDlarni tekshiring.
for(int i=0;i<4;i++)if(!sensors.getAddress(addr[i],i)){Serial.println("Sensor manzili olinmadi");while(true){relayWrite(false);delay(1000);}}
sensors.setResolution(12);WiFi.mode(WIFI_STA);WiFi.begin(WIFI_NAME,WIFI_PASS);unsigned long start=millis();while(WiFi.status()!=WL_CONNECTED&&millis()-start<20000)delay(300);Serial.println(WiFi.status()==WL_CONNECTED?WiFi.localIP():IPAddress(0,0,0,0));}
void loop(){bool ok=readSensors();if(!ok){for(int i=0;i<3;i++)heater[i]=false;relayWrite(false);displayState("XAVFSIZLIK: sensor xato");delay(1000);return;}if(millis()-lastSend>=5000){lastSend=millis();sendTelemetry();}if(millis()-lastControl>=2000){lastControl=millis();getControl();}bool any=false;for(int i=0;i<3;i++){if(tempC[i]>=35.0)heater[i]=false;any|=heater[i];}relayWrite(any);displayState(WiFi.status()==WL_CONNECTED?"Wi-Fi ulandi":"Wi-Fi uzildi");delay(500);}
