# Gantt Chart Generation Guide

## 🎨 Three Ways to Create Gantt Charts

### Method 1: Dedicated Gantt Script (Recommended)
```bash
python scripts/create_gantt.py -i <instance> -s <solver> --view <view>
```

### Method 2: Visualize Script
```bash
python scripts/visualize.py -i <instance> -s <solver>
```

### Method 3: Python Code
```python
from src.visualizer import create_gantt_chart
from src.solvers.csp_solver import CSPSolver
from src.data_loader import get_instance

instance = get_instance('abz5', './data')
solver = CSPSolver(instance)
result = solver.run()

create_gantt_chart(result['schedule'], instance, 
                  title="My Schedule", 
                  output_file='results/my_chart.png')
```

---

## 📊 Gantt Chart Views

### View 1: By Machine (Shows No Overlaps)

```bash
python scripts/create_gantt.py -i abz5 -s csp --view machine
```

**Shows:**
- Y-axis: Machines (M0, M1, M2, ...)
- X-axis: Time
- Each bar: One operation
- Color: Represents which job
- **Purpose**: Verify no two operations overlap on same machine

**Good for:**
- Checking machine utilization
- Finding bottleneck machines
- Verifying capacity constraints

---

### View 2: By Job (Shows Precedence)

```bash
python scripts/create_gantt.py -i abz5 -s csp --view job
```

**Shows:**
- Y-axis: Jobs (J0, J1, J2, ...)
- X-axis: Time
- Each bar: One operation
- Color: Represents which machine
- **Purpose**: Verify operations within job are sequential

**Good for:**
- Checking job completion times
- Verifying precedence constraints
- Seeing job-level parallelism

---

### View 3: Combined (Both Charts)

```bash
python scripts/create_gantt.py -i abz5 -s csp --view both
```

**Shows:**
- Top chart: By machine view
- Bottom chart: By job view
- **Purpose**: Complete picture of schedule

**Good for:**
- Presentations (comprehensive view)
- Debugging (see both constraints)
- Publication-quality figures

---

## 🎯 Common Use Cases

### For Presentations
```bash
# High resolution combined view
python scripts/create_gantt.py -i abz5 -s csp --view both --dpi 300 -o presentation_materials/schedule.png
```

### Compare Solvers Visually
```bash
# Create Gantt for each solver
python scripts/create_gantt.py -i abz5 -s greedy --view both -o results/abz5_greedy.png
python scripts/create_gantt.py -i abz5 -s dp --view both -o results/abz5_dp.png
python scripts/create_gantt.py -i abz5 -s csp --view both -o results/abz5_csp.png

# Compare side-by-side in presentation
```

### Focus on Machine Utilization
```bash
# Machine view only for cleaner chart
python scripts/create_gantt.py -i abz5 -s csp --view machine --dpi 200
```

### Quick Validation Check
```bash
# Job view to verify precedence
python scripts/create_gantt.py -i ft06 -s greedy --view job
```

---

## 🎨 Customization Options

### Resolution Control
```bash
--dpi 150    # Standard (default)
--dpi 200    # High quality
--dpi 300    # Publication/presentation quality
--dpi 100    # Quick preview
```

### Output Control
```bash
-o results/my_chart.png           # Specific file
--no-show                         # Save only, don't display
```

### Solver Parameters
```bash
--time-limit 120         # For CSP (default: 60s)
```

---

## 📋 Examples for Your Project

### Example 1: Generate All Views for abz5 (CSP)
```bash
# Machine view
python scripts/create_gantt.py -i abz5 -s csp --view machine -o results/abz5_csp_machines.png --dpi 300

# Job view  
python scripts/create_gantt.py -i abz5 -s csp --view job -o results/abz5_csp_jobs.png --dpi 300

# Combined
python scripts/create_gantt.py -i abz5 -s csp --view both -o results/abz5_csp_combined.png --dpi 300
```

### Example 2: Compare Greedy vs CSP Schedules
```bash
# Greedy schedule
python scripts/create_gantt.py -i abz5 -s greedy --view both -o presentation_materials/greedy_schedule.png --dpi 300

# CSP schedule
python scripts/create_gantt.py -i abz5 -s csp --view both -o presentation_materials/csp_schedule.png --dpi 300

# Show side-by-side in slides to demonstrate quality difference
```

### Example 3: Small Instance for Clear Visualization
```bash
# ft06 is smaller (6x6) - cleaner chart
python scripts/create_gantt.py -i ft06 -s csp --view both -o presentation_materials/ft06_demo.png --dpi 300
```

---

## 🖼️ What the Charts Show

### Machine View Chart
```
Machine 0: [J0====][  J3  ][    J5    ]
Machine 1: [  J1  ][J2=][J0===][    J4    ]
Machine 2: [J2==][J0=][  J1  ][J3==]
...
Time:      0    10   20   30   40   50
```
- Each bar = one operation
- Color indicates which job
- No overlaps = satisfied machine capacity constraint

### Job View Chart
```
Job 0: [M2][M0===][M1====][M3===][M4=]
Job 1: [M1====][M2===][M0====][M3==]
Job 2: [M2==][M3=][M1=][M4======]
...
Time:  0   10  20  30  40  50
```
- Each bar = one operation  
- Color indicates which machine
- Sequential layout = satisfied precedence constraint

---

## 💡 Pro Tips

1. **Use `--view both` for presentations** - Shows complete picture
2. **Use `--dpi 300` for slides** - High quality, scales well
3. **Start with small instances (ft06)** - Cleaner, easier to read
4. **Use `--no-show` for batch generation** - Saves time
5. **Machine view shows utilization** - Good for discussing efficiency
6. **Job view shows critical path** - Good for discussing bottlenecks

---

## 🎬 For Your Presentation

### Recommended Charts to Generate:

```bash
# 1. Main demo chart (abz5 with CSP)
python scripts/create_gantt.py -i abz5 -s csp --view both -o presentation_materials/main_gantt.png --dpi 300

# 2. Small instance for clarity (ft06)
python scripts/create_gantt.py -i ft06 -s csp --view both -o presentation_materials/ft06_gantt.png --dpi 300

# 3. Machine view for utilization discussion
python scripts/create_gantt.py -i abz5 -s csp --view machine -o presentation_materials/machine_view.png --dpi 300

# 4. Greedy vs CSP comparison (optional)
python scripts/create_gantt.py -i abz5 -s greedy --view both -o presentation_materials/greedy_gantt.png --dpi 300 --no-show
python scripts/create_gantt.py -i abz5 -s csp --view both -o presentation_materials/csp_gantt.png --dpi 300 --no-show
```

Then in slides, show side-by-side:
- Left: Greedy (Makespan: 1467)
- Right: CSP (Makespan: 1234)
- Caption: "CSP finds 16% better solution"

---

## 🔍 Reading the Charts

### What to Look For:

**Machine View:**
- ✅ **No overlaps** = Valid schedule
- Gaps between bars = Machine idle time
- Dense packing = Good utilization
- Long bars = Long operations (potential bottlenecks)

**Job View:**
- ✅ **Left-to-right progression** = Precedence satisfied
- Gaps within job = Waiting for machine
- Job finishing time = Last bar's end
- Longest job path = Critical path

### In Your Presentation Say:

*"This Gantt chart shows our CSP optimal solution. The top view shows operations by machine - notice there are no overlaps, proving the machine capacity constraint is satisfied. The bottom view shows operations by job - notice they progress left to right in order, proving precedence constraints are satisfied. The makespan is 1234 units."*

---

## 📁 Quick Reference

| Command | What it Does |
|---------|--------------|
| `--view machine` | Show machine utilization only |
| `--view job` | Show job progression only |
| `--view both` | Show both (recommended) |
| `--dpi 300` | High resolution for presentations |
| `-o file.png` | Save to specific file |
| `--no-show` | Don't display, just save |

**Most common:**
```bash
python scripts/create_gantt.py -i abz5 -s csp --view both --dpi 300
```