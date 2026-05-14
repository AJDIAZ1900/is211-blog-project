# IS211 Course Project: Blog Application

This project is a small web application built with Flask. The purpose of the application is to allow a user to run and manage a simple blog. Visitors can view published blog posts on the home page, and posts are displayed in reverse chronological order so the newest post appears first.

The application includes a login page at `/login`. After logging in, the user is sent to the dashboard page. The dashboard shows a table of blog posts and includes buttons to edit or delete each post. The user can also add a new post from the dashboard.

## Database Model

This project uses SQLite as the database. There are two main tables:

1. `users` table: stores user login information.
   - id
   - username
   - password

2. `posts` table: stores blog post information.
   - id
   - title
   - author
   - content
   - published_date
   - user_id

The `posts` table connects to the `users` table through the `user_id` field. This allows posts to be connected to the user who created them.

## How to Run the Project

1. Make sure Python is installed.
2. Install Flask:

```bash
pip install flask
```

3. Run the application:

```bash
python app.py
```

4. Open the web browser and go to:

```text
http://127.0.0.1:5000/
```

## Login Information

Username: `admin`

Password: `password`

## Features

- Home page displays blog posts
- Posts are shown newest first
- Login page
- Dashboard page
- Add new blog posts
- Edit existing blog posts
- Delete blog posts
- SQLite database model
