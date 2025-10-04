import psutil
import subprocess
import matplotlib.pyplot as plt

# ---------- Configurações ----------
BASE_WATTS_IDLE = 50   # consumo base do PC em idle
CPU_MAX_WATTS = 80
RAM_MAX_WATTS = 20
DISK_MAX_WATTS = 10
GPU_MAX_WATTS = 150
USB_DEVICE_WATTS = 5

# Margem de erro percentual
MARGEM = 0.3  # ±30%

# Tarifas CPFL (R$/kWh)
TARIFA = 0.47
ICMS = 0.18
PIS_COFINS = 0.0093

HORAS_USO_DIARIO = float(input("Digite o número médio de horas que você usa o PC por dia: "))

# ---------- Função para estimar consumo em watts ----------
def estimar_consumo():
    # CPU
    cpu_percent = psutil.cpu_percent(interval=1)
    cpu_watts = CPU_MAX_WATTS * (cpu_percent / 100)

    # RAM
    ram_percent = psutil.virtual_memory().percent
    ram_watts = RAM_MAX_WATTS * (ram_percent / 100)

    # Disco
    disk_io = psutil.disk_io_counters()
    disk_watts = DISK_MAX_WATTS if (disk_io.read_bytes + disk_io.write_bytes) > 0 else 0

    # GPU NVIDIA
    gpu_watts = 0
    try:
        output = subprocess.check_output(
            ['nvidia-smi', '--query-gpu=power.draw', '--format=csv,noheader,nounits']
        )
        gpu_watts = sum([float(x) for x in output.decode().splitlines()])
    except Exception:
        gpu_watts = 0

    # USB (aproximação)
    usb_count = len(psutil.disk_partitions())
    usb_watts = usb_count * USB_DEVICE_WATTS

    # Consumo total
    total_watts = BASE_WATTS_IDLE + cpu_watts + ram_watts + disk_watts + gpu_watts + usb_watts
    return total_watts

# ---------- Estimativa diária ----------
watt_estimado = estimar_consumo()
watt_min = watt_estimado * (1 - MARGEM)
watt_max = watt_estimado * (1 + MARGEM)

kwh_diario = watt_estimado * HORAS_USO_DIARIO / 1000
kwh_min = watt_min * HORAS_USO_DIARIO / 1000
kwh_max = watt_max * HORAS_USO_DIARIO / 1000

# ---------- Custo diário e mensal ----------
def calcular_custo(kwh):
    custo_base = kwh * TARIFA
    return custo_base * (1 + ICMS + PIS_COFINS)

custo_diario = calcular_custo(kwh_diario)
custo_min = calcular_custo(kwh_min)
custo_max = calcular_custo(kwh_max)

custo_mensal = custo_diario * 30
custo_mensal_min = custo_min * 30
custo_mensal_max = custo_max * 30

# ---------- Resultados ----------
print("\n=== Estimativa de Consumo do PC ===")
print(f"Consumo estimado: {watt_estimado:.1f} W")
print(f"Consumo estimado mínimo: {watt_min:.1f} W")
print(f"Consumo estimado máximo: {watt_max:.1f} W")
print(f"Consumo diário: {kwh_diario:.2f} kWh (min {kwh_min:.2f} / max {kwh_max:.2f})")
print(f"Custo diário: R${custo_diario:.2f} (min R${custo_min:.2f} / max R${custo_max:.2f})")
print(f"Custo mensal: R${cus
