# Student Management System

## Features

- Add student
- View students
- Search student
- Update student
- Delete student
- Generate student report
- Export CSV data to JSON
- Input validation
- Custom exceptions
- Logging
- Configuration management
- Modular Python files

## Technologies

- Python
- CSV
- JSON
- File Handling
- Functions
- Modules
- Exception Handling
- Logging
- Data Validation

## Run Application

Open terminal inside the project folder and run:

python main.py

## Run the PHP Student Portal

1. Create the `StudentManagementDB` database in MySQL if it does not exist.
2. Import `schema.sql` into that database.
3. Set the MySQL credentials in `db_connect.php`.
4. From the project folder, start PHP's local server:

   ```sh
   php -S 127.0.0.1:8000
   ```

5. Open `http://127.0.0.1:8000/register.php` in your browser to register or log in.
6. Log in using your roll number or email and the password you registered with.
   The dashboard shows only the profile linked to the signed-in student account.

The Python `main.py` application remains a separate terminal-based program.