import json
from app.models import db, Skill, CareerRole, RoleSkill, Course, Project, QuizQuestion

ROLE_DEFINITIONS = [
    {
        "name": "Python Developer",
        "description": "Builds backend services, scripts, and APIs using Python.",
        "skills": [("Python",1.5,True),("SQL",1.2,True),("Flask",1.2,True),("REST APIs",1.2,True),("Git",1.0,True),("Testing",0.8,True),("Docker",0.6,False),("Linux",0.6,False),("Problem Solving",0.5,True),("Communication",0.4,False)],
    },
    {
        "name": "Full Stack Developer",
        "description": "Builds end-to-end web applications across frontend and backend.",
        "skills": [("HTML",1.0,True),("CSS",1.0,True),("JavaScript",1.4,True),("React",1.3,True),("Python",1.0,True),("Flask",1.0,True),("SQL",1.1,True),("Git",1.0,True),("REST APIs",1.0,True),("Node.js",0.6,False),("Docker",0.5,False),("Communication",0.4,False)],
    },
    {
        "name": "Frontend Developer",
        "description": "Creates responsive and accessible user interfaces for web apps.",
        "skills": [("HTML",1.4,True),("CSS",1.4,True),("JavaScript",1.5,True),("React",1.4,True),("TypeScript",1.0,False),("Git",1.0,True),("REST APIs",0.8,True),("Testing",0.7,False),("Communication",0.4,False),("Problem Solving",0.5,True)],
    },
    {
        "name": "Backend Developer",
        "description": "Designs APIs, business logic, and data layers for applications.",
        "skills": [("Python",1.2,True),("Node.js",1.0,False),("Flask",1.0,False),("Express.js",1.0,False),("SQL",1.4,True),("REST APIs",1.4,True),("Git",1.0,True),("Docker",0.8,False),("Testing",0.8,True),("Linux",0.6,False),("Problem Solving",0.5,True)],
    },
    {
        "name": "Data Scientist",
        "description": "Extracts insights and builds predictive models from data.",
        "skills": [("Python",1.5,True),("Statistics",1.2,True),("Machine Learning",1.4,True),("Data Analysis",1.3,True),("Pandas",1.1,True),("NumPy",1.0,True),("Data Visualization",1.0,True),("SQL",1.0,True),("Scikit-learn",1.0,True),("Deep Learning",0.6,False),("Communication",0.5,False)],
    },
    {
        "name": "Data Analyst",
        "description": "Analyzes datasets and communicates actionable business insights.",
        "skills": [("SQL",1.4,True),("Excel",1.2,True),("Data Analysis",1.4,True),("Data Visualization",1.2,True),("Python",1.0,True),("Pandas",1.0,True),("Power BI",0.9,False),("Tableau",0.9,False),("Statistics",0.8,True),("Communication",0.6,True)],
    },
    {
        "name": "Machine Learning Engineer",
        "description": "Builds and deploys machine learning systems.",
        "skills": [("Python",1.5,True),("Machine Learning",1.5,True),("Deep Learning",1.1,True),("Scikit-learn",1.1,True),("TensorFlow",0.9,False),("PyTorch",0.9,False),("Data Analysis",1.0,True),("SQL",0.8,True),("Git",0.8,True),("Docker",0.7,False),("Statistics",0.8,True)],
    },
    {
        "name": "AI Engineer",
        "description": "Develops AI-powered applications using ML and NLP/CV techniques.",
        "skills": [("Python",1.5,True),("Machine Learning",1.3,True),("Deep Learning",1.2,True),("NLP",1.0,False),("Computer Vision",0.8,False),("TensorFlow",0.9,False),("PyTorch",0.9,False),("REST APIs",0.8,True),("SQL",0.7,True),("Git",0.8,True),("Docker",0.6,False)],
    },
    {
        "name": "Cybersecurity Analyst",
        "description": "Monitors, detects, and responds to security threats.",
        "skills": [("Cybersecurity",1.5,True),("Networking",1.3,True),("Linux",1.1,True),("Penetration Testing",1.0,False),("SIEM",1.0,True),("Python",0.8,False),("SQL",0.6,False),("Problem Solving",0.6,True),("Communication",0.5,True)],
    },
    {
        "name": "Cloud Engineer",
        "description": "Designs and manages cloud infrastructure and services.",
        "skills": [("AWS",1.4,True),("Linux",1.1,True),("Networking",1.0,True),("Docker",1.0,True),("Terraform",1.0,False),("Python",0.8,False),("CI/CD",0.9,True),("Git",0.8,True),("SQL",0.6,False),("Azure",0.6,False),("GCP",0.6,False)],
    },
    {
        "name": "DevOps Engineer",
        "description": "Automates delivery pipelines and manages reliable infrastructure.",
        "skills": [("Linux",1.2,True),("Git",1.2,True),("Docker",1.3,True),("Kubernetes",1.1,False),("CI/CD",1.3,True),("AWS",1.0,True),("Terraform",0.9,False),("Python",0.8,False),("Networking",0.8,True),("SQL",0.5,False)],
    },
    {
        "name": "Mobile App Developer",
        "description": "Builds mobile applications for Android and iOS platforms.",
        "skills": [("JavaScript",1.0,False),("React Native",1.3,True),("Flutter",1.0,False),("Kotlin",0.9,False),("Swift",0.9,False),("Mobile Development",1.4,True),("REST APIs",1.0,True),("Git",1.0,True),("Firebase",0.8,False),("Testing",0.7,False),("Problem Solving",0.5,True)],
    },
]

COURSE_CATALOG = [
    {"skill_name":"Python","title":"Python for Everybody","platform":"Coursera","url":"https://www.coursera.org/specializations/python","difficulty":"Beginner","duration":"2-3 months"},
    {"skill_name":"Python","title":"Scientific Computing with Python","platform":"freeCodeCamp","url":"https://www.freecodecamp.org/learn/scientific-computing-with-python/","difficulty":"Beginner","duration":"Self-paced"},
    {"skill_name":"JavaScript","title":"JavaScript Algorithms and Data Structures","platform":"freeCodeCamp","url":"https://www.freecodecamp.org/learn/javascript-algorithms-and-data-structures-v8/","difficulty":"Beginner","duration":"Self-paced"},
    {"skill_name":"JavaScript","title":"JavaScript Tutorial for Beginners","platform":"YouTube","url":"https://www.youtube.com/watch?v=W6NZfCO5SIk","difficulty":"Beginner","duration":"1 hour"},
    {"skill_name":"HTML","title":"Responsive Web Design","platform":"freeCodeCamp","url":"https://www.freecodecamp.org/learn/2022/responsive-web-design/","difficulty":"Beginner","duration":"Self-paced"},
    {"skill_name":"CSS","title":"Responsive Web Design","platform":"freeCodeCamp","url":"https://www.freecodecamp.org/learn/2022/responsive-web-design/","difficulty":"Beginner","duration":"Self-paced"},
    {"skill_name":"React","title":"Front End Development Libraries","platform":"freeCodeCamp","url":"https://www.freecodecamp.org/learn/front-end-development-libraries/","difficulty":"Intermediate","duration":"Self-paced"},
    {"skill_name":"React","title":"React Tutorial for Beginners","platform":"YouTube","url":"https://www.youtube.com/watch?v=SqcY0GlETPk","difficulty":"Beginner","duration":"1 hour"},
    {"skill_name":"SQL","title":"SQL Tutorial - Full Database Course for Beginners","platform":"YouTube","url":"https://www.youtube.com/watch?v=HXV3zeQKqGY","difficulty":"Beginner","duration":"4 hours"},
    {"skill_name":"SQL","title":"Introduction to SQL","platform":"Coursera","url":"https://www.coursera.org/learn/intro-sql","difficulty":"Beginner","duration":"4 weeks"},
    {"skill_name":"Git","title":"Git and GitHub for Beginners - Crash Course","platform":"YouTube","url":"https://www.youtube.com/watch?v=RGOj5yH7evk","difficulty":"Beginner","duration":"1 hour"},
    {"skill_name":"Git","title":"Introduction to Git and GitHub","platform":"Coursera","url":"https://www.coursera.org/learn/introduction-git-github","difficulty":"Beginner","duration":"4 weeks"},
    {"skill_name":"Flask","title":"Flask Course - Python Web Application Development","platform":"YouTube","url":"https://www.youtube.com/watch?v=Z1RJmh_OqeA","difficulty":"Beginner","duration":"1 hour"},
    {"skill_name":"Node.js","title":"Back End Development and APIs","platform":"freeCodeCamp","url":"https://www.freecodecamp.org/learn/back-end-development-and-apis/","difficulty":"Intermediate","duration":"Self-paced"},
    {"skill_name":"Docker","title":"Introduction to Docker containers","platform":"Microsoft Learn","url":"https://learn.microsoft.com/en-us/training/modules/intro-to-docker-containers/","difficulty":"Beginner","duration":"1-2 hours"},
    {"skill_name":"AWS","title":"AWS Cloud Practitioner Essentials","platform":"Coursera","url":"https://www.coursera.org/learn/aws-cloud-practitioner-essentials","difficulty":"Beginner","duration":"Self-paced"},
    {"skill_name":"Azure","title":"Azure Fundamentals learning path","platform":"Microsoft Learn","url":"https://learn.microsoft.com/en-us/training/paths/azure-fundamentals-describe-cloud-concepts/","difficulty":"Beginner","duration":"Self-paced"},
    {"skill_name":"GCP","title":"Google Cloud Fundamentals: Core Infrastructure","platform":"Google Cloud Skills Boost","url":"https://www.cloudskillsboost.google/course_templates/60","difficulty":"Beginner","duration":"Self-paced"},
    {"skill_name":"Machine Learning","title":"Machine Learning Specialization","platform":"Coursera","url":"https://www.coursera.org/specializations/machine-learning-introduction","difficulty":"Intermediate","duration":"2-3 months"},
    {"skill_name":"Machine Learning","title":"Machine Learning with Python","platform":"freeCodeCamp","url":"https://www.freecodecamp.org/learn/machine-learning-with-python/","difficulty":"Intermediate","duration":"Self-paced"},
    {"skill_name":"Deep Learning","title":"Deep Learning Specialization","platform":"Coursera","url":"https://www.coursera.org/specializations/deep-learning","difficulty":"Advanced","duration":"3-5 months"},
    {"skill_name":"Data Analysis","title":"Data Analysis with Python","platform":"freeCodeCamp","url":"https://www.freecodecamp.org/learn/data-analysis-with-python/","difficulty":"Beginner","duration":"Self-paced"},
    {"skill_name":"Pandas","title":"Data Analysis with Python","platform":"freeCodeCamp","url":"https://www.freecodecamp.org/learn/data-analysis-with-python/","difficulty":"Beginner","duration":"Self-paced"},
    {"skill_name":"NumPy","title":"Data Analysis with Python","platform":"freeCodeCamp","url":"https://www.freecodecamp.org/learn/data-analysis-with-python/","difficulty":"Beginner","duration":"Self-paced"},
    {"skill_name":"Data Visualization","title":"Data Visualization","platform":"freeCodeCamp","url":"https://www.freecodecamp.org/learn/data-visualization/","difficulty":"Beginner","duration":"Self-paced"},
    {"skill_name":"Statistics","title":"Statistics and Probability","platform":"Khan Academy (YouTube)","url":"https://www.youtube.com/playlist?list=PL1328115D3D8A2566","difficulty":"Beginner","duration":"Self-paced"},
    {"skill_name":"Scikit-learn","title":"Machine Learning with Python","platform":"freeCodeCamp","url":"https://www.freecodecamp.org/learn/machine-learning-with-python/","difficulty":"Intermediate","duration":"Self-paced"},
    {"skill_name":"TensorFlow","title":"Intro to TensorFlow for Deep Learning","platform":"Coursera","url":"https://www.coursera.org/learn/introduction-tensorflow","difficulty":"Intermediate","duration":"4 weeks"},
    {"skill_name":"PyTorch","title":"Introduction to Deep Learning with PyTorch","platform":"edX","url":"https://www.edx.org/learn/deep-learning/pytorch-introduction-to-deep-learning-with-pytorch","difficulty":"Intermediate","duration":"Self-paced"},
    {"skill_name":"NLP","title":"Natural Language Processing Specialization","platform":"Coursera","url":"https://www.coursera.org/specializations/natural-language-processing","difficulty":"Intermediate","duration":"3-4 months"},
    {"skill_name":"Linux","title":"Introduction to Linux","platform":"edX","url":"https://www.edx.org/learn/linux/the-linux-foundation-introduction-to-linux","difficulty":"Beginner","duration":"Self-paced"},
    {"skill_name":"Networking","title":"Computer Networking Full Course","platform":"YouTube","url":"https://www.youtube.com/watch?v=qiQR5rTSshw","difficulty":"Beginner","duration":"4 hours"},
    {"skill_name":"Cybersecurity","title":"Introduction to Cybersecurity","platform":"Microsoft Learn","url":"https://learn.microsoft.com/en-us/training/paths/describe-basic-concepts-of-cybersecurity/","difficulty":"Beginner","duration":"Self-paced"},
    {"skill_name":"CI/CD","title":"Evolve your DevOps practices (includes CI/CD)","platform":"Microsoft Learn","url":"https://learn.microsoft.com/en-us/training/paths/evolve-your-devops-practices/","difficulty":"Beginner","duration":"Self-paced"},
    {"skill_name":"Terraform","title":"Terraform on Azure fundamentals","platform":"Microsoft Learn","url":"https://learn.microsoft.com/en-us/training/paths/terraform-fundamentals/","difficulty":"Intermediate","duration":"Self-paced"},
    {"skill_name":"Kubernetes","title":"Introduction to Kubernetes","platform":"edX","url":"https://www.edx.org/learn/kubernetes/the-linux-foundation-introduction-to-kubernetes","difficulty":"Intermediate","duration":"Self-paced"},
    {"skill_name":"REST APIs","title":"Back End Development and APIs","platform":"freeCodeCamp","url":"https://www.freecodecamp.org/learn/back-end-development-and-apis/","difficulty":"Beginner","duration":"Self-paced"},
    {"skill_name":"Testing","title":"Quality Assurance","platform":"freeCodeCamp","url":"https://www.freecodecamp.org/learn/quality-assurance/","difficulty":"Intermediate","duration":"Self-paced"},
    {"skill_name":"React Native","title":"React Native Tutorial for Beginners","platform":"YouTube","url":"https://www.youtube.com/watch?v=0-S5a0eXPoc","difficulty":"Beginner","duration":"2 hours"},
    {"skill_name":"Flutter","title":"Flutter Course for Beginners","platform":"YouTube","url":"https://www.youtube.com/watch?v=VPvVD8t02U8","difficulty":"Beginner","duration":"3 hours"},
    {"skill_name":"Firebase","title":"Firebase Fundamentals","platform":"YouTube","url":"https://www.youtube.com/watch?v=2hR-uWjBAgw","difficulty":"Beginner","duration":"2 hours"},
    {"skill_name":"Power BI","title":"Get started with Microsoft Power BI","platform":"Microsoft Learn","url":"https://learn.microsoft.com/en-us/training/paths/get-started-power-bi/","difficulty":"Beginner","duration":"Self-paced"},
    {"skill_name":"Tableau","title":"Data Visualization with Tableau Specialization","platform":"Coursera","url":"https://www.coursera.org/specializations/data-visualization","difficulty":"Beginner","duration":"2-3 months"},
    {"skill_name":"Excel","title":"Work Smarter with Microsoft Excel","platform":"Microsoft Learn","url":"https://learn.microsoft.com/en-us/training/paths/work-smarter-with-microsoft-excel/","difficulty":"Beginner","duration":"Self-paced"},
    {"skill_name":"Java","title":"Java Programming and Software Engineering Fundamentals","platform":"Coursera","url":"https://www.coursera.org/specializations/java-programming","difficulty":"Beginner","duration":"3-6 months"},
    {"skill_name":"C++","title":"C++ Tutorial for Beginners - Full Course","platform":"YouTube","url":"https://www.youtube.com/watch?v=vLnPwxZdW4Y","difficulty":"Beginner","duration":"4 hours"},
    {"skill_name":"TypeScript","title":"TypeScript Course for Beginners","platform":"YouTube","url":"https://www.youtube.com/watch?v=BwuLxPH8IDs","difficulty":"Beginner","duration":"5 hours"},
    {"skill_name":"Express.js","title":"Back End Development and APIs","platform":"freeCodeCamp","url":"https://www.freecodecamp.org/learn/back-end-development-and-apis/","difficulty":"Intermediate","duration":"Self-paced"},
    {"skill_name":"Django","title":"Django for Everybody","platform":"Coursera","url":"https://www.coursera.org/specializations/django","difficulty":"Intermediate","duration":"3-4 months"},
    {"skill_name":"MongoDB","title":"MongoDB Crash Course","platform":"YouTube","url":"https://www.youtube.com/watch?v=2QQGWYe7IDU","difficulty":"Beginner","duration":"1.5 hours"},
    {"skill_name":"Kotlin","title":"Android Basics with Compose","platform":"Google Developers","url":"https://developer.android.com/courses/android-basics-compose/course","difficulty":"Beginner","duration":"Self-paced"},
    {"skill_name":"Swift","title":"Swift Programming Tutorial","platform":"YouTube","url":"https://www.youtube.com/watch?v=8Xg7E9shq0U","difficulty":"Beginner","duration":"3 hours"},
    {"skill_name":"Mobile Development","title":"Introduction to Mobile Development","platform":"Coursera","url":"https://www.coursera.org/learn/introduction-to-mobile-development","difficulty":"Beginner","duration":"4 weeks"},
    {"skill_name":"Penetration Testing","title":"Ethical Hacking in 12 Hours - Full Course","platform":"YouTube","url":"https://www.youtube.com/watch?v=fNzpcB7ODxQ","difficulty":"Intermediate","duration":"12 hours"},
    {"skill_name":"SIEM","title":"Introduction to Microsoft Sentinel","platform":"Microsoft Learn","url":"https://learn.microsoft.com/en-us/training/modules/intro-to-azure-sentinel/","difficulty":"Beginner","duration":"1 hour"},
    {"skill_name":"Computer Vision","title":"Computer Vision Basics","platform":"Coursera","url":"https://www.coursera.org/learn/computer-vision-basics","difficulty":"Intermediate","duration":"4 weeks"},
    {"skill_name":"Communication","title":"Improving Communication Skills","platform":"Coursera","url":"https://www.coursera.org/learn/wharton-communication-skills","difficulty":"Beginner","duration":"4 weeks"},
    {"skill_name":"Problem Solving","title":"Effective Problem-Solving and Decision-Making","platform":"Coursera","url":"https://www.coursera.org/learn/problem-solving","difficulty":"Beginner","duration":"4 weeks"},
    {"skill_name":"Teamwork","title":"Teamwork Skills: Communicating Effectively in Groups","platform":"Coursera","url":"https://www.coursera.org/learn/teamwork-skills-effective-communication","difficulty":"Beginner","duration":"4 weeks"},
]

PROJECT_CATALOG = [
    {"role_name":"Python Developer","title":"Expense Tracker","description":"CLI/desktop/web app to track income and expenses with categories and summaries.","difficulty":"Beginner","required_skills":["Python","SQL"],"learning_outcomes":["CRUD operations","Data persistence","Basic analytics"]},
    {"role_name":"Python Developer","title":"Weather Dashboard","description":"Fetch and display weather data from a public API with caching.","difficulty":"Beginner","required_skills":["Python","REST APIs"],"learning_outcomes":["API integration","Error handling","Data parsing"]},
    {"role_name":"Python Developer","title":"Inventory Management System","description":"Manage products, stock levels, and reports.","difficulty":"Intermediate","required_skills":["Python","SQL","Flask"],"learning_outcomes":["Backend design","Database modeling","Authentication basics"]},
    {"role_name":"Python Developer","title":"REST API Application","description":"Build a RESTful API with authentication and tests.","difficulty":"Intermediate","required_skills":["Python","Flask","REST APIs","Testing"],"learning_outcomes":["API design","Validation","Automated testing"]},
    {"role_name":"Python Developer","title":"Automated File Organizer","description":"Script that organizes files by type/date with logging.","difficulty":"Beginner","required_skills":["Python"],"learning_outcomes":["File handling","Automation","Scripting"]},
    {"role_name":"Full Stack Developer","title":"Task Manager Web App","description":"Full-stack app with auth, tasks CRUD, and filters.","difficulty":"Intermediate","required_skills":["React","Flask","SQL","REST APIs"],"learning_outcomes":["Frontend-backend integration","Auth","State management"]},
    {"role_name":"Full Stack Developer","title":"Student Portfolio Platform","description":"Portfolio builder with profile, projects, and contact form.","difficulty":"Beginner","required_skills":["HTML","CSS","JavaScript"],"learning_outcomes":["Responsive UI","Forms","Component design"]},
    {"role_name":"Full Stack Developer","title":"Job Tracker Dashboard","description":"Track applications, statuses, and notes with charts.","difficulty":"Intermediate","required_skills":["React","Python","SQL"],"learning_outcomes":["Dashboards","Charts","Data modeling"]},
    {"role_name":"Frontend Developer","title":"Responsive Landing Page","description":"Build a modern responsive landing page with accessibility in mind.","difficulty":"Beginner","required_skills":["HTML","CSS"],"learning_outcomes":["Layout","Responsive design","Accessibility"]},
    {"role_name":"Frontend Developer","title":"React Todo + Filters","description":"Todo app with filters, persistence, and reusable components.","difficulty":"Beginner","required_skills":["React","JavaScript"],"learning_outcomes":["Component state","Hooks","UI patterns"]},
    {"role_name":"Frontend Developer","title":"Dashboard UI","description":"Interactive dashboard with charts and API data.","difficulty":"Intermediate","required_skills":["React","JavaScript","REST APIs"],"learning_outcomes":["API consumption","Charts","UX"]},
    {"role_name":"Backend Developer","title":"Blog REST API","description":"REST API for posts/comments with JWT auth.","difficulty":"Intermediate","required_skills":["Python","Flask","SQL","REST APIs"],"learning_outcomes":["API design","Auth","DB relations"]},
    {"role_name":"Backend Developer","title":"URL Shortener Service","description":"Service that shortens URLs and tracks clicks.","difficulty":"Beginner","required_skills":["Python","SQL"],"learning_outcomes":["Routing","Data modeling","Validation"]},
    {"role_name":"Data Analyst","title":"Sales Data Analysis","description":"Analyze sales CSV data and produce insights and charts.","difficulty":"Beginner","required_skills":["Python","Pandas","Data Visualization"],"learning_outcomes":["Data cleaning","EDA","Visualization"]},
    {"role_name":"Data Analyst","title":"Excel KPI Dashboard","description":"Build a KPI dashboard using Excel/Power BI.","difficulty":"Beginner","required_skills":["Excel","Data Analysis"],"learning_outcomes":["Reporting","KPIs","Dashboards"]},
    {"role_name":"Data Scientist","title":"Customer Churn Prediction","description":"Train a model to predict churn and explain features.","difficulty":"Intermediate","required_skills":["Python","Machine Learning","Pandas","Scikit-learn"],"learning_outcomes":["Modeling","Evaluation","Feature engineering"]},
    {"role_name":"Data Scientist","title":"Exploratory Data Analysis Project","description":"EDA on a public dataset with visual insights.","difficulty":"Beginner","required_skills":["Python","Data Analysis","Data Visualization"],"learning_outcomes":["EDA","Storytelling","Visualization"]},
    {"role_name":"Machine Learning Engineer","title":"ML Model API","description":"Serve a trained model behind a REST API.","difficulty":"Intermediate","required_skills":["Python","Machine Learning","REST APIs"],"learning_outcomes":["Model serving","APIs","Versioning basics"]},
    {"role_name":"Machine Learning Engineer","title":"Image Classifier","description":"Train and evaluate an image classifier.","difficulty":"Intermediate","required_skills":["Python","Deep Learning"],"learning_outcomes":["DL workflow","Evaluation","Experimentation"]},
    {"role_name":"AI Engineer","title":"Resume Skill Extractor","description":"NLP app that extracts skills from resumes.","difficulty":"Intermediate","required_skills":["Python","NLP","REST APIs"],"learning_outcomes":["NLP pipelines","Parsing","Evaluation"]},
    {"role_name":"AI Engineer","title":"Chatbot FAQ Assistant","description":"Build a simple FAQ assistant using retrieval/rules.","difficulty":"Beginner","required_skills":["Python","NLP"],"learning_outcomes":["Text processing","Intent matching","UX basics"]},
    {"role_name":"Cybersecurity Analyst","title":"Log Analysis Lab","description":"Analyze sample logs to detect suspicious events.","difficulty":"Beginner","required_skills":["Linux","Cybersecurity","SIEM"],"learning_outcomes":["Log analysis","Threat detection","Reporting"]},
    {"role_name":"Cybersecurity Analyst","title":"Network Scanning Practice","description":"Set up a lab and document network scan findings.","difficulty":"Intermediate","required_skills":["Networking","Linux"],"learning_outcomes":["Networking basics","Scanning","Documentation"]},
    {"role_name":"Cloud Engineer","title":"Deploy a Web App on AWS","description":"Deploy a simple app using core AWS services.","difficulty":"Intermediate","required_skills":["AWS","Linux"],"learning_outcomes":["Cloud deployment","Networking","Security basics"]},
    {"role_name":"Cloud Engineer","title":"Infrastructure as Code Demo","description":"Provision cloud resources with Terraform.","difficulty":"Intermediate","required_skills":["Terraform","AWS"],"learning_outcomes":["IaC","Automation","Reproducibility"]},
    {"role_name":"DevOps Engineer","title":"CI/CD Pipeline Demo","description":"Create a CI pipeline that runs tests and builds artifacts.","difficulty":"Intermediate","required_skills":["Git","CI/CD","Testing"],"learning_outcomes":["Automation","Pipelines","Quality gates"]},
    {"role_name":"DevOps Engineer","title":"Containerized App Deployment","description":"Containerize an app and run it with Docker.","difficulty":"Beginner","required_skills":["Docker","Linux"],"learning_outcomes":["Containers","Images","Runtime config"]},
    {"role_name":"Mobile App Developer","title":"Habit Tracker App","description":"Mobile app to track habits with local storage.","difficulty":"Beginner","required_skills":["Mobile Development","React Native"],"learning_outcomes":["Mobile UI","State","Persistence"]},
    {"role_name":"Mobile App Developer","title":"API-Powered News App","description":"Mobile app that consumes a public news API.","difficulty":"Intermediate","required_skills":["Mobile Development","REST APIs"],"learning_outcomes":["API integration","Lists","Navigation"]},
]

QUIZ_QUESTIONS = [
    {"skill_name":"Python","difficulty":"Beginner","question":"What is the output of len([1, 2, 3])?","options":["2","3","4","Error"],"correct_option":1,"explanation":"The list has three elements, so len() returns 3."},
    {"skill_name":"Python","difficulty":"Beginner","question":"Which keyword defines a function in Python?","options":["func","def","function","lambda"],"correct_option":1,"explanation":"Python uses the def keyword to define functions."},
    {"skill_name":"Python","difficulty":"Intermediate","question":"What does a list comprehension return?","options":["A tuple","A generator only","A new list","A dictionary"],"correct_option":2,"explanation":"A list comprehension constructs and returns a new list."},
    {"skill_name":"JavaScript","difficulty":"Beginner","question":"Which keyword declares a block-scoped variable?","options":["var","let","define","int"],"correct_option":1,"explanation":"let declares a block-scoped variable in JavaScript."},
    {"skill_name":"JavaScript","difficulty":"Beginner","question":"What is the result of typeof []?","options":["array","object","list","undefined"],"correct_option":1,"explanation":"In JavaScript, arrays are objects, so typeof [] returns 'object'."},
    {"skill_name":"React","difficulty":"Beginner","question":"What hook is used for local component state?","options":["useData","useState","useClass","useStore"],"correct_option":1,"explanation":"useState is the built-in hook for local state."},
    {"skill_name":"React","difficulty":"Intermediate","question":"Props in React are:","options":["Mutable inside child","Read-only inputs to components","Global variables","Only for classes"],"correct_option":1,"explanation":"Props are read-only inputs passed to components."},
    {"skill_name":"SQL","difficulty":"Beginner","question":"Which SQL clause filters rows?","options":["ORDER BY","WHERE","GROUP BY","SELECT"],"correct_option":1,"explanation":"WHERE filters rows based on conditions."},
    {"skill_name":"SQL","difficulty":"Beginner","question":"Which statement retrieves data?","options":["GET","SELECT","FETCH","READ"],"correct_option":1,"explanation":"SELECT is used to query data from tables."},
    {"skill_name":"Git","difficulty":"Beginner","question":"Which command creates a new Git repository?","options":["git start","git init","git new","git create"],"correct_option":1,"explanation":"git init initializes a new repository."},
    {"skill_name":"Git","difficulty":"Beginner","question":"Which command shows changed files status?","options":["git status","git show","git check","git log --files"],"correct_option":0,"explanation":"git status displays working tree status."},
    {"skill_name":"Flask","difficulty":"Beginner","question":"Flask is a:","options":["Database","Python web framework","Frontend library","Operating system"],"correct_option":1,"explanation":"Flask is a lightweight Python web framework."},
    {"skill_name":"Data Analysis","difficulty":"Beginner","question":"Which step usually comes first in data analysis?","options":["Model deployment","Data collection/understanding","Hyperparameter tuning","A/B testing only"],"correct_option":1,"explanation":"Understanding and collecting data is a common first step."},
    {"skill_name":"Machine Learning","difficulty":"Beginner","question":"Supervised learning uses:","options":["Labeled data","No data","Only images","Only unlabeled data"],"correct_option":0,"explanation":"Supervised learning learns from labeled examples."},
    {"skill_name":"Machine Learning","difficulty":"Intermediate","question":"Overfitting means a model:","options":["Performs well on new data only","Learns noise and performs poorly on new data","Has too little capacity","Cannot train"],"correct_option":1,"explanation":"Overfitting fits training noise and generalizes poorly."},
    {"skill_name":"Docker","difficulty":"Beginner","question":"A Docker image is:","options":["A running container","A template for containers","A VM","A database"],"correct_option":1,"explanation":"Images are immutable templates used to create containers."},
    {"skill_name":"AWS","difficulty":"Beginner","question":"AWS S3 is primarily used for:","options":["Object storage","Virtual machines only","DNS only","Code editing"],"correct_option":0,"explanation":"Amazon S3 is an object storage service."},
    {"skill_name":"Linux","difficulty":"Beginner","question":"Which command lists directory contents?","options":["cd","ls","pwd","mkdir"],"correct_option":1,"explanation":"ls lists files and directories."},
    {"skill_name":"Networking","difficulty":"Beginner","question":"What does IP stand for?","options":["Internet Protocol","Internal Process","Input Port","Integrated Packet"],"correct_option":0,"explanation":"IP stands for Internet Protocol."},
    {"skill_name":"Cybersecurity","difficulty":"Beginner","question":"Phishing is:","options":["A firewall type","A social engineering attack","A database index","A backup method"],"correct_option":1,"explanation":"Phishing tricks users into revealing sensitive information."},
]


def seed_data():
    from .skill_extractor import SKILL_CATALOG
    existing = {s.name for s in Skill.query.all()}
    for item in SKILL_CATALOG:
        if item["name"] not in existing:
            db.session.add(Skill(name=item["name"], category=item["category"], aliases=json.dumps(item.get("aliases", []))))
    db.session.commit()

    skill_map = {s.name: s for s in Skill.query.all()}
    for role_def in ROLE_DEFINITIONS:
        role = CareerRole.query.filter_by(name=role_def["name"]).first()
        if not role:
            role = CareerRole(name=role_def["name"], description=role_def["description"], recommended_projects=json.dumps([]))
            db.session.add(role)
            db.session.flush()
        existing_rs = {(rs.skill_id) for rs in RoleSkill.query.filter_by(role_id=role.id).all()}
        for skill_name, weight, required in role_def["skills"]:
            skill = skill_map.get(skill_name)
            if not skill:
                skill = Skill(name=skill_name, category="technical", aliases=json.dumps([skill_name.lower()]))
                db.session.add(skill)
                db.session.flush()
                skill_map[skill_name] = skill
            if skill.id not in existing_rs:
                db.session.add(RoleSkill(role_id=role.id, skill_id=skill.id, importance_weight=weight, is_required=required))
    db.session.commit()

    if Course.query.count() == 0:
        for c in COURSE_CATALOG:
            db.session.add(Course(**c))
        db.session.commit()

    if Project.query.count() == 0:
        for p in PROJECT_CATALOG:
            db.session.add(Project(
                role_name=p["role_name"],
                title=p["title"],
                description=p["description"],
                difficulty=p["difficulty"],
                required_skills=json.dumps(p["required_skills"]),
                learning_outcomes=json.dumps(p["learning_outcomes"]),
            ))
        db.session.commit()

    for role in CareerRole.query.all():
        titles = [p.title for p in Project.query.filter_by(role_name=role.name).limit(6).all()]
        role.recommended_projects = json.dumps(titles)
    db.session.commit()

    if QuizQuestion.query.count() == 0:
        for q in QUIZ_QUESTIONS:
            db.session.add(QuizQuestion(
                skill_name=q["skill_name"],
                difficulty=q["difficulty"],
                question=q["question"],
                options=json.dumps(q["options"]),
                correct_option=q["correct_option"],
                explanation=q["explanation"],
            ))
        db.session.commit()
