"""Constanten en registerdefinities voor Solis omvormers."""

DOMAIN = "ha_modbus_profiles"
CONF_HUB = "hub"
CONF_ADDRESS = "address"
CONF_PROFILE = "profile"
CONF_OFFSET = "address_offset"

HUB_TYPE_SERIAL = "serial"
HUB_TYPE_TCP = "tcp"

# Profiel: send_offset = -1 voor 4G (tabeladres - 1 verzenden), 0 voor Ver3.7-machines
PROFILES = {
    "solis_4g_3p": "Solis 4G 3-fase (offset -1)",
    "solis_ver37": "Solis Ver3.7 (na mid-2023, geen offset)",
}

# (naam, tabeladres, aantal registers, registerfunctie, type, schaal, unit, device_class, state_class)
# registerfunctie: 4 = holding/input lezen via FC04, 3 = FC03
SENSOR_DEFS = [
    # --- Basis / vermogen ---
    ("active_power",       3005, 2, 4, "s32", 1,   "W",   "power",    "measurement"),
    ("dc_total_power",     3007, 2, 4, "u32", 1,   "W",   "power",    "measurement"),
    ("energy_total",       3009, 2, 4, "u32", 1,   "kWh", "energy",   "total_increasing"),
    ("energy_month",       3011, 2, 4, "u32", 1,   "kWh", "energy",   "total_increasing"),
    ("energy_last_month",  3013, 2, 4, "u32", 1,   "kWh", "energy",   "total"),
    ("energy_today",       3015, 1, 4, "u16", 1,   "kWh", "energy",   "total_increasing"),
    ("energy_yesterday",   3016, 1, 4, "u16", 1,   "kWh", "energy",   "total"),
    # --- DC ---
    ("dc_voltage_1",       3021, 1, 4, "u16", 0.1, "V",   "voltage",  "measurement"),
    ("dc_current_1",       3022, 1, 4, "u16", 0.1, "A",   "current",  "measurement"),
    ("dc_voltage_2",       3023, 1, 4, "u16", 0.1, "V",   "voltage",  "measurement"),
    ("dc_current_2",       3024, 1, 4, "u16", 0.1, "A",   "current",  "measurement"),
    # --- AC 3-fase ---
    ("voltage_ab",         3033, 1, 4, "u16", 0.1, "V",   "voltage",  "measurement"),
    ("voltage_bc",         3034, 1, 4, "u16", 0.1, "V",   "voltage",  "measurement"),
    ("voltage_ca",         3035, 1, 4, "u16", 0.1, "V",   "voltage",  "measurement"),
    ("current_a",          3036, 1, 4, "u16", 0.1, "A",   "current",  "measurement"),
    ("current_b",          3037, 1, 4, "u16", 0.1, "A",   "current",  "measurement"),
    ("current_c",          3038, 1, 4, "u16", 0.1, "A",   "current",  "measurement"),
    # --- Status ---
    ("inverter_temperature", 3041, 1, 4, "s16", 0.1, "°C",  "temperature", "measurement"),
    ("grid_frequency",       3042, 1, 4, "u16", 0.01, "Hz", "frequency",  "measurement"),
    ("inverter_status",      3043, 1, 4, "u16", 1,   None,  None,       None),
    ("power_limit_pct",      3049, 1, 4, "u16", 1,   "%",   None,       "measurement"),
    ("reactive_power",       3055, 2, 4, "s32", 1,   "var", "reactive_power", "measurement"),
    ("apparent_power",       3058, 2, 4, "s32", 1,   "VA",  "apparent_power", "measurement"),
    ("meter_power",          3084, 2, 4, "s32", 1,   "W",   "power",    "measurement"),
    ("meter_generation",     3080, 2, 4, "u32", 1,   "Wh",  "energy",   "total_increasing"),
    ("fault_code_1",         3096, 1, 4, "u16", 1,   None,  None,       None),
]

STATUS_MEANINGS = {
    0: "Standby", 1: "Normaal (grid-tied)", 2: "Fout",
    3: "Uitgeschakeld (commando)", 4: "Zacht start", 5: "Derating",
    6: "Beperkt (limiting)", 7: "Backup overload", 8: "Off-grid",
}

ALARM_DEFS = [
    ("grid_over_voltage",   2501), ("grid_under_voltage", 2502),
    ("grid_over_frequency", 2503), ("grid_under_frequency", 2504),
    ("no_grid",             2506), ("dc_over_voltage",    2513),
    ("dc_bus_over_voltage", 2514), ("temperature_protection", 2534),
    ("ground_fault",        2535), ("leakage_current",    2536),
    ("relay_fault",         2537), ("igbt_over_current",  2558),
    ("fan_fault_warning",   2575),
]

REG_GRID_ONOFF = 5000        # FC05: 0xFF00 aan, 0x0000 uit
REG_POWER_LIMIT = 3051       # FC06: % (0-100), verstuurd als 3050 bij offset -1