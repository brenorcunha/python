import math
import random
# ==============================================================================
random.seed(42) # Fixed seed for reproducible practice runs (remove for random weather)
DAYS = 30 # Simulation length (days)
LATITUDE = -23.2 # Latitude in degrees (e.g., -23.2 for Vale do Paraíba / SP, -15.6 for MT)
CAD = 65.0 # Capacidade de Água Disponível (mm) - Typical Brazilian Latossolo 
KC = 1.15 # Crop Coefficient (e.g., Soybean/Maize reproductive stage)
# ==============================================================================
# 2. BUILT-IN WEATHER GENERATOR (No External Data Needed)
# ==============================================================================
def generate_brazil_day(day, lat_deg):
    """Generates synthetic tropical weather (Tmin, Tmax, Rain) & calculates ET0 via Hargreaves."""
    # Extraterrestrial radiation (Ra) approximation for tropical/subtropical Brazil
    lat_rad = math.radians(lat_deg)
    doy = 15 + day # Simulating mid-summer (January/February)
    dr = 1 + 0.033 * math.cos(2 * math.pi / 365 * doy)
    decl = 0.409 * math.sin(2 * math.pi / 365 * doy - 1.39)
    ws = math.acos(-math.tan(lat_rad) * math.tan(decl))
    ra = (24 * 60 / math.pi) * 0.0820 * dr * ( ws * math.sin(lat_rad) * math.sin(decl) + math.cos(lat_rad) * math.cos(decl) * math.sin(ws))
    # Simulate a classic Brazilian "Veranico" (dry spell) between days 10 and 22
    is_veranico = 10 <= day <= 22
    
    if is_veranico:
        rain = 0.0 if random.random() > 0.1 else round(random.uniform(1.0, 4.0), 1)
        t_max = round(random.uniform(31.0, 35.5), 1)
        t_min = round(random.uniform(19.0, 22.0), 1)
    else:
        # Convective summer afternoon rains
        rain = round(random.uniform(8.0, 32.0), 1) if random.random() < 0.45 else 0.0
        t_max = round(random.uniform(26.5, 30.5), 1)
        t_min = round(random.uniform(17.5, 20.5), 1)
        
    # Hargreaves-Samani ET0 Equation (requires only Temperature & Latitude)
    t_mean = (t_max + t_min) / 2.0
    et0 = 0.0023 * (t_mean + 17.8) * math.sqrt(max(0.0, t_max - t_min)) * (ra * 0.408)
    return t_min, t_max, rain, round(et0, 2)
# ==============================================================================
# 3. THORNTHWAITE-MATHER & ISNA WATER STRESS SIMULATION
# ==============================================================================
arm = CAD # Start with soil at full field capacity (mm)
print(f"{'Day':<4} | {'Tmax':<5} | {'Rain':<6} | {'ET0':<5} | {'ARM':<6} | {'ISNA':<5} | {'Water Stress Status'}")
print("-" * 74)

for day in range(1, DAYS + 1):
    tmin, tmax, rain, et0 = generate_brazil_day(day, LATITUDE) 
    etc = et0 * KC
    balance = rain - etc
    # Soil moisture update (Exponential drying curve)
    if balance >= 0:
        arm_new = min(CAD, arm + balance)
        eta = etc
    else:
        arm_new = arm * math.exp(balance / CAD)
        eta = rain + (arm - arm_new)
    
    arm = arm_new
    
    if etc > 0:
        isna = eta / etc 
    else: isna=1.0
    # Water Requirement Satisfaction Index
    # ZARC / Embrapa Risk Classification
    if isna >= 0.65:
        status = "Optimal (No Stress)"
    elif isna >= 0.55:
        status = "Moderate Stress"
    else:
        status = "SEVERE STRESS (Veranico)"

    print(f"{day:<4} | {tmax:<5.1f} | {rain:<6.1f} | {et0:<5.2f} | {arm:<6.1f} | {isna:<5.2f} | {status}")