from openai import OpenAI
from company_info import COMPANY_INFO
import os
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=os.getenv("OPENROUTER_API_KEY")
)

def generate_cold_email(name, bio, company):
    prompt = f"""
You are an expert cold email writer for AliSquare. 
Follow the EXACT structure outlined below.

### EMAIL STRUCTURE (Mandatory)

1. **Summarize Their Work**  
   - Show that we understand their expertise, role, achievements, or the company's focus.  
   - Sound impressed, genuine, and specific.

2. **Collaboration Angle**  
   - Explain how AliSquare can complement, optimize, or strengthen what they already do.  
   - Mention opportunities for integration, innovation, automation, or improved efficiency.

3. **Introduce AliSquare**  
   - Briefly explain what AliSquare is.  
   - Mention IoT, cloud-native development, dashboards, telemetry, automation, etc.  
   - Include 1 relevant example project (Mining Fleet OR SafeNest) — only one unless very relevant.

4. **Impact & Achievements**  
   - Show how we have helped clients save costs (up to $300k), improve efficiency, increase utilization, reduce downtime, or adopt scalable SaaS models.  
   - Include one financial achievement, one market achievement, and one technology achievement (from COMPANY_INFO).

5. **CTA**  
   - Suggest a short 15–20 min introductory call.

### Lead Information
Name: {name}
Experience/Bio: {bio}
Company: {company}

### AliSquare Information (Internal Reference)
{COMPANY_INFO}

Write the email in 120–180 words, professional yet friendly, persuasive but not pushy.
Do NOT add placeholder text like [Your Name].
"""

    response = client.chat.completions.create(
        model="gpt-5.1",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=1000
    )
    return response.choices[0].message.content
 