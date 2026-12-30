# Student Result Management System



A Python-based desktop application for managing student academic records, calculating examination results, and generating PDF result reports.



## Project Overview



The Student Result Management System provides a role-based interface to manage student information and academic performance. It uses Python Tkinter for the graphical interface and MySQL for database management.



## Key Features



\- Role-Based Login System

\- Admin Dashboard

\- Teacher Dashboard

\- Student Dashboard

\- Add, Update and Delete Student Records

\- Search Student Records

\- Automatic Result Calculation

\- Total Marks and Percentage Calculation

\- Grade Calculation

\- View Student Results

\- Export Student Results as PDF

\- Bcrypt Password Verification

\- MySQL Database Integration

\- Environment Variable Configuration



## User Roles



### Admin

\- Manage student records.

\- View dashboard analytics.

\- Add, update and delete student information.



### Teacher

\- Access the teacher workspace.

\- Review student academic records.

\- Update student marks.

\- Export student result reports.



### Student

\- Access the student dashboard.

\- View their linked academic result.



## Technologies Used



\- Python 3.14

\- Tkinter

\- MySQL

\- MySQL Connector

\- Bcrypt

\- ReportLab

\- Python-dotenv

\- Git and GitHub



## Database



Database name: `student\_result`



Tables:

\- `students`

\- `users`



## Installation and Setup



### 1. Clone the Repository



```bash

git clone YOUR\_GITHUB\_REPOSITORY\_URL

```



### 2. Install Dependencies



```bash

python -m pip install -r requirements.txt

```



### 3. Configure MySQL



\- Start MySQL Server.

\- Create a database named `student\_result`.

\- Set up the required `students` and `users` tables.



### 4. Configure Environment Variables



Create a `.env` file in the project root:



```env

DB\_HOST=localhost

DB\_USER=root

DB\_PASSWORD=your\_mysql\_password

DB\_NAME=student\_result

```



Replace `your\_mysql\_password` with your local MySQL password.



### 5. Run the Application



```bash

python login.py

```



## Security



\- Password verification uses Bcrypt.

\- Database credentials are stored in environment variables.

\- The `.env` file is excluded from Git tracking.

\- Separate interfaces are provided for Admin, Teacher and Student roles.



## Developer



\*\*Priya Rani\*\*



BCA Student | Python Developer



GitHub: \[priyarani-codes](https://github.com/priyarani-codes)



\---



Developed as an academic project to demonstrate Python programming, database management and desktop application development.


