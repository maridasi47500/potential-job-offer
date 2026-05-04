INSERT INTO city (name, region) VALUES
('Cayenne', 'Guyane'),
('Kourou', 'Guyane'),
('Saint-Laurent-du-Maroni', 'Guyane');

INSERT INTO sector (name, city_id) VALUES
('Informatique', 1),
('Administration', 1),
('Réseaux & Télécoms', 1);

INSERT INTO job_offer (title, source, city_id, sector_id) VALUES
('Développeur Python', 'Indeed', 1, 1),
('Technicien Systèmes', 'MeteoJob', 1, 1),
('Administrateur Réseau', 'Job Interim Guyane', 1, 3);

INSERT INTO skill (name) VALUES
('Python'),
('SQL'),
('Linux'),
('Gestion de projet'),
('Support technique');

INSERT INTO user (name, city_id) VALUES
('Anne Honyme', 1),
('Jean Anonyme', 1);

INSERT INTO user_skill VALUES
(1, 1), (1, 2), (1, 3),   -- Anne : Python, SQL, Linux
(2, 4), (2, 5);           -- Jean : Gestion de projet, Support

