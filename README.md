# Smart Paint Estimator (TM471B)

A local rule-based web application built with Flask and MariaDB/MySQL to estimate interior painting areas, materials, labor costs, and export PDF quotes based on Egyptian market rates.

## Project Structure
- app.py: Main Flask application and routes.
- calculator.py: Rule-based area, deduction, and cost calculation logic.
- pdf_generator.py: PDF quote generation (ReportLab).
- email_sender.py: Email delivery logic.
- config.py & constants.py: Configuration and constants.
- database.sql & migrate.sql: Database schema and migrations.
- templates/: HTML templates (including admin/ views).
- requirements.txt: Python dependencies.

## Setup & Run (Localhost)
1. Create and activate a virtual environment:
   python -m venv venv
   venv\Scripts\activate
2. Install dependencies:
   pip install -r requirements.txt
3. Import the database (database.sql, then migrate.sql if needed) into MariaDB/MySQL.
4. Configure the SMTP_PASSWORD in config.py (or via environment variables) before testing email sending.
5. Run the app:
   python app.py
   (Or use create_admin.py if an admin account needs to be initialized.)

## Notes
- Security: The SMTP password has been removed before submission for security purposes; add your own password/app password to test email delivery.
- Pricing & Data: Calculations use rule-based Egyptian market rates and room color previews; historical quotes retain a JSON snapshot.