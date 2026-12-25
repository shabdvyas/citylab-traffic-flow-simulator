import random, math
# approach: (name, arrival veh/hr, saturation veh/hr, lanes)
APPROACHES = [("North", 620, 1800, 2), ("South", 540, 1800, 2),
              ("East", 430, 1650, 1), ("West", 380, 1650, 1)]

def webster(approaches, lost=8):
    ratios = [q / (s * lanes) for _, q, s, lanes in approaches]
    y = sum(ratios)
    cycle = (1.5 * lost + 5) / max(0.05, 1 - y) if y < 1 else 180
    cycle = min(180, max(40, cycle))
    greens = [(r / y) * (cycle - lost) for r in ratios]
    return cycle, greens, ratios

def simulate(approaches, greens, cycle, minutes=30, seed=7):
    rng = random.Random(seed)
    queues = [0.0] * len(approaches); delay = [0.0] * len(approaches)
    maxq = [0.0] * len(approaches); served = [0.0] * len(approaches)
    # green windows are sequential within each cycle
    starts, t = [], 0.0
    for g in greens:
        starts.append(t); t += g + 2  # 2s amber/all-red per phase
    for sec in range(minutes * 60):
        phase_t = sec % cycle
        for i, (name, q, s, lanes) in enumerate(approaches):
            arrivals = rng.poisson(q / 3600) if hasattr(rng, "poisson") else \
                (1 if rng.random() < q / 3600 else 0) + (1 if rng.random() < (q / 3600) % 1 else 0)
            queues[i] += arrivals
            if starts[i] <= phase_t < starts[i] + greens[i]:
                discharge = min(queues[i], s * lanes / 3600)
                queues[i] -= discharge; served[i] += discharge
            delay[i] += queues[i]
            maxq[i] = max(maxq[i], queues[i])
    return queues, delay, maxq, served

def los(delay_per_veh):
    for limit, grade in [(10, "A"), (20, "B"), (35, "C"), (55, "D"), (80, "E")]:
        if delay_per_veh <= limit: return grade
    return "F"

def main():
    cycle, greens, ratios = webster(APPROACHES)
    print(f"Webster optimal cycle: {cycle:.0f}s  (sum flow ratio Y={sum(ratios):.3f})")
    queues, delay, maxq, served = simulate(APPROACHES, greens, cycle)
    print(f"{'Approach':<8}{'Green':>7}{'Served':>8}{'MaxQ':>7}{'AvgDelay':>10}  LOS")
    for i, (name, q, s, lanes) in enumerate(APPROACHES):
        avg = delay[i] / max(1.0, served[i] + queues[i])
        print(f"{name:<8}{greens[i]:>6.0f}s{served[i]:>8.0f}{maxq[i]:>7.1f}{avg:>9.1f}s  {los(avg)}")
    total_delay = sum(delay) / max(1.0, sum(served))
    print(f"\nOverall average delay: {total_delay:.1f}s/veh -> LOS {los(total_delay)}")
    print("Tip: approaches at LOS D or worse need an extra lane or longer green share.")

if __name__ == "__main__":
    main()
