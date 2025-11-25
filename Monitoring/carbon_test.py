from codecarbon import EmissionsTracker
import time

# Initialize the tracker
tracker = EmissionsTracker(
    project_name="AI Carbon Tracker",
    measure_power_secs=1,        # Measure energy every second
    tracking_mode="machine",     # Tracks full system (CPU, RAM, GPU if available)
    log_level="info",
    output_file="data/emissions.csv"   # <<-- Save inside data folder
)

print("🌿 Starting carbon tracking for your system...")

# Start tracking
tracker.start()

# Simulate AI workload (CPU + potential GPU usage)
total = 0
for i in range(10_000_000):
    total += i

# Add a small sleep to simulate longer workloads
time.sleep(2)

# Stop tracking
emissions = tracker.stop()

print(f"✅ Test complete. CO₂ emitted: {emissions:.8f} kg")
print("📁 Data logged in data/emissions.csv")
