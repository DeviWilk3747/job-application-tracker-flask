CREATE TABLE IF NOT EXISTS applications (
    id SERIAL PRIMARY KEY,
    company VARCHAR(200) NOT NULL,
    job_title VARCHAR(200) NOT NULL,
    location VARCHAR(200),
    job_link VARCHAR(200),
    date_applied DATE NOT NULL,
    status TEXT NOT NULL CHECK (status IN ('Applied', 'Interviewing', 'Rejected', 'Offer', 'Saved')),
    follow_up_date DATE,
    notes TEXT
);