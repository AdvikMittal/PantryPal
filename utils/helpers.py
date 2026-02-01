from datetime import datetime, date

def days_until_expiry(use_by_date: str) -> int:
    try:
        expiry = datetime.strptime(use_by_date, "%Y-%m-%d").date()
        today = date.today()
        return (expiry - today).days
    except:
        return 999

def format_expiry_warning(days: int) -> str:
    if days < 0:
        return "⚠️ EXPIRED"
    elif days == 0:
        return "🔴 Expires today"
    elif days <= 3:
        return f"🟠 Expires in {days} days"
    elif days <= 7:
        return f"🟡 Expires in {days} days"
    else:
        return f"🟢 {days} days left"
