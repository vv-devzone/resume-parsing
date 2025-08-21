-- phpMyAdmin SQL Dump
-- version 5.2.1
-- https://www.phpmyadmin.net/
--
-- Host: 127.0.0.1
-- Generation Time: Jun 06, 2025 at 10:16 AM
-- Server version: 10.4.32-MariaDB
-- PHP Version: 8.2.12

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Database: `talentsyncdb`
--

-- --------------------------------------------------------

--
-- Table structure for table `ts_job_descriptions`
--

CREATE TABLE `ts_job_descriptions` (
  `id` int(11) NOT NULL,
  `role_id` int(11) DEFAULT NULL,
  `file_path` varchar(255) NOT NULL,
  `uploaded_date` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `ts_job_descriptions`
--

INSERT INTO `ts_job_descriptions` (`id`, `role_id`, `file_path`, `uploaded_date`) VALUES
(17, 1, 'static\\uploads\\jd_Job_Description_Varun_1749118066.pdf', '2025-06-05 10:07:46'),
(19, 6, 'static\\uploads\\jd_C_1749118503.pdf', '2025-06-05 10:15:03'),
(22, 7, 'static\\uploads\\jd_Defect_jd_1749184841.pdf', '2025-06-06 04:40:42');

-- --------------------------------------------------------

--
-- Table structure for table `ts_match_results`
--

CREATE TABLE `ts_match_results` (
  `id` int(11) NOT NULL,
  `resume_id` int(11) DEFAULT NULL,
  `jd_id` int(11) DEFAULT NULL,
  `jd_resume_hash` varchar(32) DEFAULT NULL,
  `score` float DEFAULT NULL,
  `matched_skills` text DEFAULT NULL,
  `lacking_skills` text DEFAULT NULL,
  `fit_reasoning` text DEFAULT NULL,
  `project_relevance` text DEFAULT NULL,
  `skill_percentages` text DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `ts_match_results`
--

INSERT INTO `ts_match_results` (`id`, `resume_id`, `jd_id`, `jd_resume_hash`, `score`, `matched_skills`, `lacking_skills`, `fit_reasoning`, `project_relevance`, `skill_percentages`) VALUES
(27, 18, 17, '07be2e80110f05df8d37f15b6299880a', 64, '[\"Python\", \"Django\", \"HTML\", \"CSS\", \"Bootstrap\", \"MySQL\", \"Visual Basic 6.0\"]', '[\"OpenAI\", \"TensorFlow\", \"OpenCV\", \"Figma\"]', 'The candidate has strong web development skills which are relevant for the role, but lacks experience in specific AI tools and design software.', 'The candidate\'s experience in Web Application Design and UI/UX Development aligns well with the job requirements.', '{\"Python\": 100, \"Django\": 100, \"HTML\": 100, \"CSS\": 100, \"Bootstrap\": 100, \"MySQL\": 100, \"OpenAI\": 0, \"TensorFlow\": 0, \"OpenCV\": 0, \"Figma\": 0, \"Visual Basic 6.0\": 100}'),
(29, 20, 17, '3da93ac8c172b74fbaf5079ac25bada8', 0, '[]', '[\"Python\", \"Django\", \"HTML\", \"CSS\", \"Bootstrap\", \"MySQL\", \"OpenAI\", \"TensorFlow\", \"OpenCV\", \"Figma\", \"Visual Basic 6.0\"]', 'The candidate does not possess any of the technical skills required for the job, which are essential for the role.', 'The candidate\'s projects are not mentioned, so their relevance cannot be determined.', '{\"Python\": 0, \"Django\": 0, \"HTML\": 0, \"CSS\": 0, \"Bootstrap\": 0, \"MySQL\": 0, \"OpenAI\": 0, \"TensorFlow\": 0, \"OpenCV\": 0, \"Figma\": 0, \"Visual Basic 6.0\": 0}'),
(30, 21, 19, '7c544f9f5ad9b7e2fe43f11740100d24', 0, '[]', '[\"Modern C++ (C++14, C++17)\", \"Software Development\", \"Debugging\", \"Linux\", \"QNX\", \"Python\", \"Bash\", \"CMake\", \"Bazel\", \"ROS/ROS2\"]', 'The candidate\'s skills do not align with any of the required skills for the job. The job requires expertise in Modern C++, Linux, QNX, and specific tools like CMake and Bazel, which the candidate does not possess. The candidate\'s skills are focused on Java, Spring, SQL, Terraform, and Front-end technologies, which are unrelated to the job requirements.', 'No project information is provided to evaluate relevance to the job description.', '{\"Modern C++ (C++14, C++17)\": 0, \"Software Development\": 0, \"Debugging\": 0, \"Linux\": 0, \"QNX\": 0, \"Python\": 0, \"Bash\": 0, \"CMake\": 0, \"Bazel\": 0, \"ROS/ROS2\": 0}'),
(33, 24, 22, '7bc8be739150442eb9f65d8b4e4ad5c2', 60, '[\"SQL\"]', '[\"Python\", \"Flask\", \"Docker\", \"CI/CD\"]', 'The candidate has some relevant skills such as SQL, but lacks most of the required skills like Python, Flask, Docker, and CI/CD, which are crucial for the role.', 'Without specific project details, it\'s challenging to assess relevance, but the candidate\'s skills in SQL suggest potential alignment with the role\'s requirements.', '{\"Python\": 0, \"Flask\": 0, \"SQL\": 100, \"Docker\": 0, \"CI/CD\": 0}');

-- --------------------------------------------------------

--
-- Table structure for table `ts_parsed_jds`
--

CREATE TABLE `ts_parsed_jds` (
  `id` int(11) NOT NULL,
  `jd_id` int(11) DEFAULT NULL,
  `required_skills` text DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `ts_parsed_jds`
--

INSERT INTO `ts_parsed_jds` (`id`, `jd_id`, `required_skills`) VALUES
(13, 17, '[\"Python\", \"Django\", \"HTML\", \"CSS\", \"Bootstrap\", \"MySQL\", \"OpenAI\", \"TensorFlow\", \"OpenCV\", \"Figma\", \"Visual Basic 6.0\"]'),
(15, 19, '[\"Modern C++ (C++14, C++17)\", \"Software Development\", \"Debugging\", \"Linux\", \"QNX\", \"Python\", \"Bash\", \"CMake\", \"Bazel\", \"ROS/ROS2\"]'),
(18, 22, '[]');

-- --------------------------------------------------------

--
-- Table structure for table `ts_parsed_resumes`
--

CREATE TABLE `ts_parsed_resumes` (
  `id` int(11) NOT NULL,
  `resume_id` int(11) DEFAULT NULL,
  `name` varchar(100) DEFAULT NULL,
  `email` varchar(100) DEFAULT NULL,
  `phone` varchar(15) DEFAULT NULL,
  `linkedin` varchar(255) DEFAULT NULL,
  `job_title` varchar(50) DEFAULT NULL,
  `skills` text DEFAULT NULL,
  `experience` text DEFAULT NULL,
  `education` text DEFAULT NULL,
  `certifications` text DEFAULT NULL,
  `projects` text DEFAULT NULL,
  `location` varchar(100) DEFAULT NULL,
  `industry_domain` varchar(100) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `ts_parsed_resumes`
--

INSERT INTO `ts_parsed_resumes` (`id`, `resume_id`, `name`, `email`, `phone`, `linkedin`, `job_title`, `skills`, `experience`, `education`, `certifications`, `projects`, `location`, `industry_domain`) VALUES
(16, 18, 'Varun Aravind.V', 'varunaravind2003@gmail.com', '+91 8220851506', 'https://linkedin.com/in/Varunaravind', 'Not Mentioned', 'Web Application Design, UI/UX Design Development, Prototyping, Wireframing, HTML, CSS, Bootstrap, Django, Python, Database Management: MySQL, AI Integration, Visual Basic 6.0', '2 months at GB Tech Corp and 12 days at Pixel Expert', 'B.Tech in Information Technology from Anna University, Senior Secondary from NSN Memorial School', 'Not Mentioned', 'Digital Marketing Agency Website, Blood Bank Management System, Wireframing and Prototyping with Figma', 'Chennai, Tamil Nadu, India', 'Information Technology'),
(18, 20, 'Pravin Kumar.A', 'pravinprabu282@gmail.com', '+91 9345029251', 'https://www.linkedin.com/in/pravin-kumar-16a03a280', 'Software Developer', 'Application Design, Coding, Security System, Communication Skill, Problem-solving, Creativity, Time Management, Eye for Detail', 'Internship at GB Tech Corp, Chennai, Tamil Nadu (July 2024 - August 2024), Internship at Cognifyz Technologies (June 2024 - July 2024)', 'HSC from Kamaraj Matriculation Higher Secondary School, Kovilpatti (2020 - 2021), B.Tech in Information Technology from University College of Engineering, BIT Campus, Trichy (Expected Apr 2025, Cum. GPA: 7.51/10)', 'Attended Workshop on Artificial Intelligence: Image Processing in Python, Attended 2 Days Workshop on Artificial Intelligence Based Image Processing Implementation Using VLSI Design, Completed UI/UX Beginners course from Great Learning', 'Development of Websites using HTML, CSS, JavaScript, Login forms using Visual Basics 2021.net version, Digital Marketing Agency website integration with Artificial Intelligence using Python & Django frameworks', 'Thoothukudi, Chennai', 'IT Services'),
(19, 21, 'Komal Sharma', 'Not mentioned', 'Not mentioned', 'Not mentioned', 'Member of Technical Staff III', 'Java, Spring, SQL, Terraform, Front-end technologies', '8 years in software development', 'B.Tech in Computer Science, Post Graduate Diploma in IT Management', 'Oracle certified in Java SE 7, Professional Scrum Master - I', 'Distributed firewall for ESXi hosts, VMware NSX Terraform, Oracle Fusion Pricing, Verizon Reseller Solution Suite', 'Not mentioned', 'IT Services'),
(22, 24, 'Praveen Kumar', 'Praveen.peruka92@gmail.com', '6305339265', '', 'Software Test Engineer', 'Core Java, SQL, Selenium WebDriver, TestNG, Maven, Postman, Oracle, SQL Server, Manual Testing, Selenium Automation, Database Testing, API Testing', '4+ years in Software Testing', 'B. Tech from Arjun College of Science & Technology, JNTU Hyderabad', '', 'Individual Savings Account (ISA), State Form Business Insurance, DTC E-commerce Application', '', 'Banking, Insurance, E-Commerce');

-- --------------------------------------------------------

--
-- Table structure for table `ts_resumes`
--

CREATE TABLE `ts_resumes` (
  `id` int(11) NOT NULL,
  `candidate_id` int(11) DEFAULT NULL,
  `role_id` int(11) DEFAULT NULL,
  `file_path` varchar(255) NOT NULL,
  `name` varchar(100) DEFAULT NULL,
  `role` varchar(50) DEFAULT NULL,
  `match_score` float DEFAULT NULL,
  `uploaded_date` timestamp NOT NULL DEFAULT current_timestamp(),
  `status` enum('profiles','shortlisted','withheld','rejected') DEFAULT 'profiles',
  `feedback` text DEFAULT NULL,
  `jd_resume_hash` varchar(32) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `ts_resumes`
--

INSERT INTO `ts_resumes` (`id`, `candidate_id`, `role_id`, `file_path`, `name`, `role`, `match_score`, `uploaded_date`, `status`, `feedback`, `jd_resume_hash`) VALUES
(18, 3, 1, 'static\\uploads\\resume_3_1749117976.pdf', 'resume_3_1749117976.pdf', NULL, 64, '2025-06-05 10:06:16', 'withheld', NULL, '07be2e80110f05df8d37f15b6299880a'),
(20, 3, 1, 'static\\uploads\\resume_3_1749118267.pdf', 'resume_3_1749118267.pdf', NULL, 0, '2025-06-05 10:11:07', 'rejected', NULL, '3da93ac8c172b74fbaf5079ac25bada8'),
(21, 2, 6, 'static\\uploads\\resume_2_1749118448.docx', 'resume_2_1749118448.docx', NULL, 0, '2025-06-05 10:14:08', 'rejected', NULL, '7c544f9f5ad9b7e2fe43f11740100d24'),
(24, 3, 7, 'static\\uploads\\resume_3_1749184412.docx', 'resume_3_1749184412.docx', NULL, 60, '2025-06-06 04:33:32', 'profiles', NULL, '7bc8be739150442eb9f65d8b4e4ad5c2');

-- --------------------------------------------------------

--
-- Table structure for table `ts_roles`
--

CREATE TABLE `ts_roles` (
  `id` int(11) NOT NULL,
  `name` varchar(50) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `ts_roles`
--

INSERT INTO `ts_roles` (`id`, `name`) VALUES
(6, 'C++ Developer'),
(7, 'Defect Manager'),
(1, 'Software engineer');

-- --------------------------------------------------------

--
-- Table structure for table `ts_users`
--

CREATE TABLE `ts_users` (
  `id` int(11) NOT NULL,
  `username` varchar(50) DEFAULT NULL,
  `email` varchar(100) DEFAULT NULL,
  `mobile` varchar(15) DEFAULT NULL,
  `password` varchar(255) NOT NULL,
  `role` enum('candidate','admin') NOT NULL,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `ts_users`
--

INSERT INTO `ts_users` (`id`, `username`, `email`, `mobile`, `password`, `role`, `created_at`) VALUES
(1, 'adminafsar', 'afsarshafi10@gmail.com', '9790324002', 'scrypt:32768:8:1$tUqSIaJtWOqipQF6$3f1ebc027fea1e54c08ba2beeb87e7035184506d0ea563a84c203f34409312d75bc3cec936ca15e254bd2bbaef1195e11f96ab103ea74cb40308adfb839bd728', 'admin', '2025-06-03 10:08:46'),
(2, 'afzal2007shafi@gmail.com', 'afzal2007shafi@gmail.com', '9876543210', 'scrypt:32768:8:1$b8tQUIfmmacN1R9D$75476f4437cd01bc0f09aa207493d8aef41997a7705a05215d3a71085472c13812d73255a191decd937b632c649dc3f2fc88923139d67cf4ccfb7421f30758c5', 'candidate', '2025-06-03 10:42:13'),
(3, 'shafimohammedafsar.19@gmail.com', 'shafimohammedafsar.19@gmail.com', '0123456789', 'scrypt:32768:8:1$cJjMR77lmzBXk1qO$2a61c36736def72df4a6af0d5b7f61906830dd538a0993ea4e7137483a96fa5276f515f08ff2c15022c91b0afaeb15278f2487e2c1547550bb9e82d395ea24bb', 'candidate', '2025-06-05 07:40:38'),
(4, 'adminafzal', 'afzal@gmail.com', '9999999999', 'scrypt:32768:8:1$yQnQh9ExqstPlFcT$099ec253b24cbdb39bf1262fb0396ee27a510eac3d350fb48f4d817e2f6c3b8c4a30249cbae279f3829cddc876e103397c1286175a2240330a6ff470f9a1e81c', 'admin', '2025-06-05 10:20:50');

--
-- Indexes for dumped tables
--

--
-- Indexes for table `ts_job_descriptions`
--
ALTER TABLE `ts_job_descriptions`
  ADD PRIMARY KEY (`id`),
  ADD KEY `ts_job_descriptions_ibfk_1` (`role_id`);

--
-- Indexes for table `ts_match_results`
--
ALTER TABLE `ts_match_results`
  ADD PRIMARY KEY (`id`),
  ADD KEY `resume_id` (`resume_id`),
  ADD KEY `jd_id` (`jd_id`);

--
-- Indexes for table `ts_parsed_jds`
--
ALTER TABLE `ts_parsed_jds`
  ADD PRIMARY KEY (`id`),
  ADD KEY `jd_id` (`jd_id`);

--
-- Indexes for table `ts_parsed_resumes`
--
ALTER TABLE `ts_parsed_resumes`
  ADD PRIMARY KEY (`id`),
  ADD KEY `resume_id` (`resume_id`);

--
-- Indexes for table `ts_resumes`
--
ALTER TABLE `ts_resumes`
  ADD PRIMARY KEY (`id`),
  ADD KEY `candidate_id` (`candidate_id`),
  ADD KEY `ts_resumes_ibfk_2` (`role_id`);

--
-- Indexes for table `ts_roles`
--
ALTER TABLE `ts_roles`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `name` (`name`);

--
-- Indexes for table `ts_users`
--
ALTER TABLE `ts_users`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `username` (`username`),
  ADD UNIQUE KEY `email` (`email`),
  ADD UNIQUE KEY `mobile` (`mobile`);

--
-- AUTO_INCREMENT for dumped tables
--

--
-- AUTO_INCREMENT for table `ts_job_descriptions`
--
ALTER TABLE `ts_job_descriptions`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=23;

--
-- AUTO_INCREMENT for table `ts_match_results`
--
ALTER TABLE `ts_match_results`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=34;

--
-- AUTO_INCREMENT for table `ts_parsed_jds`
--
ALTER TABLE `ts_parsed_jds`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=19;

--
-- AUTO_INCREMENT for table `ts_parsed_resumes`
--
ALTER TABLE `ts_parsed_resumes`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=24;

--
-- AUTO_INCREMENT for table `ts_resumes`
--
ALTER TABLE `ts_resumes`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=26;

--
-- AUTO_INCREMENT for table `ts_roles`
--
ALTER TABLE `ts_roles`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=8;

--
-- AUTO_INCREMENT for table `ts_users`
--
ALTER TABLE `ts_users`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=5;

--
-- Constraints for dumped tables
--

--
-- Constraints for table `ts_job_descriptions`
--
ALTER TABLE `ts_job_descriptions`
  ADD CONSTRAINT `ts_job_descriptions_ibfk_1` FOREIGN KEY (`role_id`) REFERENCES `ts_roles` (`id`) ON DELETE SET NULL;

--
-- Constraints for table `ts_match_results`
--
ALTER TABLE `ts_match_results`
  ADD CONSTRAINT `ts_match_results_ibfk_1` FOREIGN KEY (`resume_id`) REFERENCES `ts_resumes` (`id`) ON DELETE CASCADE,
  ADD CONSTRAINT `ts_match_results_ibfk_2` FOREIGN KEY (`jd_id`) REFERENCES `ts_job_descriptions` (`id`) ON DELETE CASCADE;

--
-- Constraints for table `ts_parsed_jds`
--
ALTER TABLE `ts_parsed_jds`
  ADD CONSTRAINT `ts_parsed_jds_ibfk_1` FOREIGN KEY (`jd_id`) REFERENCES `ts_job_descriptions` (`id`) ON DELETE CASCADE;

--
-- Constraints for table `ts_parsed_resumes`
--
ALTER TABLE `ts_parsed_resumes`
  ADD CONSTRAINT `ts_parsed_resumes_ibfk_1` FOREIGN KEY (`resume_id`) REFERENCES `ts_resumes` (`id`) ON DELETE CASCADE;

--
-- Constraints for table `ts_resumes`
--
ALTER TABLE `ts_resumes`
  ADD CONSTRAINT `ts_resumes_ibfk_1` FOREIGN KEY (`candidate_id`) REFERENCES `ts_users` (`id`) ON DELETE CASCADE,
  ADD CONSTRAINT `ts_resumes_ibfk_2` FOREIGN KEY (`role_id`) REFERENCES `ts_roles` (`id`) ON DELETE SET NULL;
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
