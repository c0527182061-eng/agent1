
import numpy as np
from scipy.optimize import milp, LinearConstraint, Bounds

def settle_expenses(paid_agorot, step=10, time_limit=60):
    names = list(paid_agorot)
    n = len(names)
    paid = [paid_agorot[x] for x in names]
    total = sum(paid)
    if total % step or any(p % step for p in paid):
        step = 1
    low, extra = divmod(total // step, n)   # extra בנות משלמות step נוסף
    paid = [p // step for p in paid]

    k = n * n
    size = 2 * k + n                        # סכומים, האם יש העברה, מי משלמת את התוספת
    cost = np.zeros(size); cost[k:2*k] = 1
    upper = np.zeros(size); upper[2*k:] = 1
    rows, lows, highs = [], [], []

    def add(row, lo, hi):
        rows.append(row); lows.append(lo); highs.append(hi)

    for i in range(n):
        row = np.zeros(size)
        for j in range(n):
            row[i*n+j] += 1
            row[j*n+i] -= 1
            if paid[i] <= low and paid[j] > low:
                cap = low + 1 - paid[i]
                upper[i*n+j] = cap; upper[k+i*n+j] = 1
                link = np.zeros(size); link[i*n+j] = 1; link[k+i*n+j] = -cap
                add(link, -np.inf, 0)
        row[2*k+i] = -1
        add(row, low - paid[i], low - paid[i])
    row = np.zeros(size); row[2*k:] = 1
    add(row, extra, extra)

    integrality = np.ones(size); integrality[:k] = 0
    res = milp(cost, constraints=LinearConstraint(np.array(rows), lows, highs),
               integrality=integrality, bounds=Bounds(0, upper),
               options={"time_limit": time_limit})
    if res.x is None:
        raise RuntimeError("לא נמצא פתרון בזמן שהוקצב")
    return [{"from": names[i], "to": names[j],
             "amount_agorot": int(round(res.x[i*n+j])) * step}
            for i in range(n) for j in range(n) if res.x[i*n+j] > 0.5]