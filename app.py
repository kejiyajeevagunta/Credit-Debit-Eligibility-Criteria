from flask import Flask, render_template, request
from datetime import datetime

app = Flask(__name__)

def calculate_age(dob_str):
    """Calculate age based on DOB string (format YYYY-MM-DD)."""
    try:
        dob = datetime.strptime(dob_str, "%Y-%m-%d")
        today = datetime.today()
        age = today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))
        return age
    except Exception:
        return None

@app.route('/')
def home():
    """Display the loan eligibility form."""
    return render_template('index.html')

@app.route('/check_eligibility', methods=['POST'])
def check_eligibility():
    """Process form input and determine loan eligibility."""
    try:
        name = request.form.get('name')
        dob = request.form.get('dob')
        credit_score = int(request.form.get('credit_score'))
        salary = float(request.form.get('salary'))
        immigration = request.form.get('immigration')

        # --- Step 1: Check age ---
        age = calculate_age(dob)
        if age is None:
            return render_template('result.html', name=name, result="❌ Error", reason="Invalid Date of Birth format.")
        if not (18 <= age <= 60):
            return render_template('result.html', name=name, result="❌ Loan Rejected",
                                   reason=f"Age {age} not within 18–60 years.")

        # --- Step 2: Credit Score ---
        if credit_score <= 650:
            return render_template('result.html', name=name, result="❌ Loan Rejected",
                                   reason=f"Credit score {credit_score} too low (must be > 650).")

        # --- Step 3: Salary ---
        if salary <= 80000:
            return render_template('result.html', name=name, result="❌ Loan Rejected",
                                   reason=f"Salary ${salary:,.2f} below $80,000 requirement.")

        # --- Step 4: Immigration Eligibility ---
        immigration = immigration.lower().strip()
        if immigration == "h1b visa":
            eligible_amount = 400000
        elif immigration in ["opt", "cpt", "b1 visa"]:
            eligible_amount = 200000
        elif immigration in ["gc", "green card", "permanent residency", "citizen"]:
            eligible_amount = 1000000
        else:
            return render_template('result.html', name=name, result="❌ Loan Rejected",
                                   reason=f"Immigration status '{immigration}' not eligible.")

        # --- Approved ---
        return render_template('result.html', name=name, result="✅ Loan Approved",
                               reason=f"Eligible loan amount: ${eligible_amount:,.0f}")

    except Exception as e:
        # Handle any unexpected errors gracefully
        return render_template('result.html', name="Unknown", result="⚠️ Error Occurred", reason=str(e))

if __name__ == '__main__':
    app.run(debug=True)
