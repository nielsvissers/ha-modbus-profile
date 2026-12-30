{
  "key": "uniek_kort",                      // verplicht, = bestandsnaam
  "name": "Leesbare naam",                  // verplicht
  "manufacturer": "Merk",                   // verplicht
  "function_code": 4,                       // standaard leesfunctie: 3 of 4
  "address_offset": 0,                      // verzonden adres = tabeladres + offset
  "poll_interval": 10,                      // standaard pollinterval in seconden
  "sensors": [                              // entiteiten
    {"key": "voltage", "address": 0, "count": 2, "dtype": "f32",
     "scale": 1, "unit": "V", "device_class": "voltage", "state_class": "measurement"}
  ],
  "binary_sensors": [                       // optioneel, FC02 discrete inputs
    {"key": "relay_alarm", "address": 2537}
  ],
  "controls": [                             // optioneel, schrijfbare registers
    {"key": "power_limit", "address": 3051, "min": 0, "max": 100, "unit": "%", "type": "number"},
    {"key": "grid_onoff",  "address": 5000, "on": 65280, "off": 0, "type": "switch"}
  ],
  "detect": {"equals": [1020]}              // optioneel: waarden voor autodetectie
}