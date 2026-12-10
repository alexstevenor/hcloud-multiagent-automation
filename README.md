# HCloud Innovation — Multi-Agent Operations Copilot

**Authors:** Alexander Orsulak & Ammar Al-naqeeb  
**GitHub Repository:** https://github.com/alexstevenor/hcloud-multiagent-automation  

## Five Required Live Demo Scenarios
1. **HR Policy Query:** `"How many vacation days do I get after two years?"`
2. **Finance + HR Cross-Check Query:** `"Can my travel claim of 420 dollars hotel for 2 nights, 110 dollars meals, and 85 dollars transport be reimbursed?"`
3. **IT Support Query:** `"My email password expired and I am locked out."`
4. **Edge Case — Vague Clarification Loop:** `"Help me with my form."`
5. **Edge Case — Out-of-Scope Policy Gap:** `"Can the company pay for my pet iguana's dental surgery?"`

## Quick Start
1. Create `.env` with `EC2_PUBLIC_IP=<your-ec2-ip>`
2. Run `PYTHONPATH=. python3 src/ingest.py`
3. Run `streamlit run app.py`
