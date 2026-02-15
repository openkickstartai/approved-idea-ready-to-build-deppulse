# DepPulse 🫀

**Dependency vital signs monitoring and alerting system.**

DepPulse scans your Python project's dependencies and checks their health signals
via the PyPI API — release freshness, maturity, and metadata quality — then
produces a scored report with actionable alerts.

## Install

```bash
git clone https://github.com/openks/deppulse.git
cd deppulse
pip install -r requirements.txt
```

## Usage

```bash
# Human-readable report
python main.py requirements.txt

# JSON output for CI pipelines
python main.py requirements.txt --json
```

### Example Output

```
DepPulse scanning 3 dependencies...

✅ requests                       score= 94/100  [OK] Healthy
⚠️  stale-lib                      score= 38/100  [WARNING] No release in 400 days
🔴 abandoned-pkg                  score=  6/100  [CRITICAL] No release in 900 days

============================================================
Average health: 46/100 | Critical: 1 | Warning: 1
```

## Health Scoring

| Signal    | Weight | Criteria                     |
|-----------|--------|------------------------------|
| Freshness | 40 pts | Days since last PyPI release  |
| Maturity  | 30 pts | Total number of releases      |
| Metadata  | 30 pts | Homepage, license, summary    |

## Alert Levels

| Level    | Condition              | Exit Code |
|----------|------------------------|-----------|
| OK       | Released < 180 days    | 0         |
| INFO     | Released 180–365 days  | 0         |
| WARNING  | Released 365–730 days  | 0         |
| CRITICAL | Released > 730 days    | 2         |

## GitHub Actions Integration

Add to your workflow — the process exits with code `2` when any
CRITICAL dependency is detected, failing the pipeline.

```yaml
- run: python main.py requirements.txt
```

## License

MIT
