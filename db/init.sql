CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(150) NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    role VARCHAR(20) NOT NULL DEFAULT 'user',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS courses (
    id SERIAL PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    university VARCHAR(200) NOT NULL,
    duration VARCHAR(50),
    fees VARCHAR(100),
    description TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS comments (
    id SERIAL PRIMARY KEY,
    course_id INTEGER NOT NULL REFERENCES courses(id) ON DELETE CASCADE,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    comment TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS ratings (
    id SERIAL PRIMARY KEY,
    course_id INTEGER NOT NULL REFERENCES courses(id) ON DELETE CASCADE,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    rating INTEGER NOT NULL CHECK (rating >= 1 AND rating <= 5),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(course_id, user_id)
);

INSERT INTO users (name, email, password_hash, role)
VALUES (
    'Admin User',
    'admin@example.com',
    'scrypt:32768:8:1$Rx1iO4XQLZbBzWzg$661f36a499c0b03ada3b0c2627cf55175385059207905db2c036f775653a1abdf70f14999a5e6dc36af3727c82b02f77f3cf55a991c60c8435e99d883d1c4e6',
    'admin'
)
ON CONFLICT (email) DO NOTHING;

INSERT INTO courses (title, university, duration, fees, description) VALUES
('MSc Computer Science', 'University of Oxford', '1 year', '£35,000', 'Advanced master degree covering algorithms, software engineering, artificial intelligence, security, distributed systems, and research methods. Students explore theory and practical implementation through laboratory work, projects, seminars, and a final dissertation.'),
('MS Computer Science', 'Stanford University', '2 years', '$65,000 per year', 'Graduate program focused on artificial intelligence, systems, theory, human-computer interaction, databases, and software engineering. The course supports specialization through electives, research groups, and industry-oriented projects.'),
('MSc Advanced Computer Science', 'University of Manchester', '1 year', '£31,000', 'Specialized postgraduate course covering machine learning, data engineering, cyber security, and modern software systems. Students gain practical experience in designing scalable applications and solving real-world computing problems.'),
('Master of Computer Science', 'University of Illinois Urbana-Champaign', '1.5 - 2 years', '$23,000 - $38,000', 'Professional graduate program with courses in cloud computing, data mining, machine learning, and scalable software development. The program is suitable for students aiming for advanced software engineering and data roles.'),
('MSc Artificial Intelligence and Computer Science', 'University of Birmingham', '1 year', '£29,000', 'Course combining computer science foundations with AI, neural networks, natural language processing, and intelligent systems. It includes practical AI projects, research methods, and advanced programming modules.'),
('MSc Data Science and Computer Science', 'University of London', '1 - 2 years', '£18,000', 'Postgraduate program focused on databases, big data, data visualization, machine learning, and software development. Students learn how to build data-driven systems and evaluate analytical solutions.')
ON CONFLICT DO NOTHING;

CREATE INDEX IF NOT EXISTS idx_comments_course_id ON comments(course_id);
CREATE INDEX IF NOT EXISTS idx_comments_user_id ON comments(user_id);
CREATE INDEX IF NOT EXISTS idx_ratings_course_id ON ratings(course_id);
CREATE INDEX IF NOT EXISTS idx_ratings_user_id ON ratings(user_id);
