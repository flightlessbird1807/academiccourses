# Master Degree Computer Science Courses Web App

A full-fledged web application that displays Master Degree courses in Computer Science from a PostgreSQL database. Visitors can create an account, login, view course details, and submit comments.

## Features

- Course listing page
- Course search
- Course detail page
- User signup
- User login/logout
- Password hashing
- Session-based authentication
- Logged-in visitors can submit comments
- User dashboard showing submitted comments
- Admin course add page
- PostgreSQL database
- Nginx web server
- Dockerfile
- docker-compose infrastructure setup

## Tech Stack

- Python Flask
- PostgreSQL
- Gunicorn
- Nginx
- Docker and Docker Compose
- HTML/CSS

## Project Structure

```txt
cs-masters-courses/
├── app/
│   ├── app.py
│   ├── static/css/style.css
│   └── templates/
│       ├── base.html
│       ├── index.html
│       ├── course_detail.html
│       ├── login.html
│       ├── signup.html
│       ├── dashboard.html
│       └── add_course.html
├── db/init.sql
├── Dockerfile
├── docker-compose.yml
├── nginx.conf
├── requirements.txt
└── README.md
```

## Run the Project

Make sure Docker is installed, then run:

```bash
docker-compose up --build
```

Open the website:

```txt
http://localhost:8080
```

## Demo Accounts

Admin:

```txt
Email: admin@example.com
Password: admin123
```

Normal users can register using the signup page.

## Database Tables

- `users` stores registered users
- `courses` stores master degree course information
- `comments` stores visitor comments linked to users and courses

## GitHub Submission

Push this folder to GitHub and submit your repository link.

Example:

```txt
https://github.com/your-username/cs-masters-courses
```


## Public and Login-Protected Behaviour

- Visitors without login can see the course list and a short course summary.
- Full course description and fees are hidden until login.
- Visitor comments are hidden until login.
- Submitting comments requires login.
- Rating a course requires login.
- Logged-in users can view their own comments and ratings from the dashboard.

## Demo Login

Admin account:

```txt
Email: admin@example.com
Password: admin123
```
