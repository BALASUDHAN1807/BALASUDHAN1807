<picture><source media="(prefers-color-scheme: dark)" srcset="assets/banner-dark.svg"><img src="assets/banner.svg" width="100%" alt="Balasudhan R. Messy signals in, useful software out."></picture>

# Vanakkam, I'm Balasudhan

I'm a computer science student who builds applied machine learning and the web apps around it. My projects start with a messy signal, like a camera image, a sensor reading or someone describing a symptom, and end as something a person can open and use.

A project that nobody can open is a draft, so all eight below have a live demo.

<table>
<tr><td><b>Looking for</b></td><td>An internship in AI and machine learning</td></tr>
<tr><td><b>Studying</b></td><td>B.Tech in Computer Science and Engineering, SRM Institute of Science and Technology, 2024 to 2028</td></tr>
<tr><td><b>Based in</b></td><td>Kattankulathur, Tamil Nadu, India</td></tr>
<tr><td><b>Reach me</b></td><td><a href="mailto:rbalasudhan1807@gmail.com">Email</a>, <a href="https://www.linkedin.com/in/rbalasudhan/">LinkedIn</a> or my <a href="https://balasudhan-portfolio.vercel.app">portfolio</a></td></tr>
</table>

## Projects

<p align="center">
<a href="https://github.com/BALASUDHAN1807/echogesture"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/echogesture-dark.svg"><img src="assets/echogesture.svg" width="49%" alt="EchoGesture. 217 of 258 test videos read correctly."></picture></a>
<a href="https://github.com/BALASUDHAN1807/WaferSense-AI"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/wafersense-dark.svg"><img src="assets/wafersense.svg" width="49%" alt="WaferSense AI. 292 of 307 test parts judged correctly."></picture></a>
<a href="https://github.com/BALASUDHAN1807/CLIMATEPRED-X"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/climatepred-dark.svg"><img src="assets/climatepred.svg" width="49%" alt="ClimatePred AI. Closer than a simple guess in all six cities."></picture></a>
<a href="https://github.com/BALASUDHAN1807/smart_health_ai"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/smarthealth-dark.svg"><img src="assets/smarthealth.svg" width="49%" alt="SmartHealth AI. Chest pain is never marked as routine."></picture></a>
<a href="https://github.com/BALASUDHAN1807/onlinebanking"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/kdbank-dark.svg"><img src="assets/kdbank.svg" width="49%" alt="KDBank. Two payments at once can't overdraw."></picture></a>
<a href="https://github.com/BALASUDHAN1807/airguard"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/airguard-dark.svg"><img src="assets/airguard.svg" width="49%" alt="AirGuard TN. Live air quality for all 38 districts."></picture></a>
<a href="https://github.com/BALASUDHAN1807/CAREER-ZERO"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/careerzero-dark.svg"><img src="assets/careerzero.svg" width="49%" alt="CAREER//ZERO. Topics return just before you forget them."></picture></a>
<a href="https://github.com/BALASUDHAN1807/8-puzzle-game"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/puzzle-dark.svg"><img src="assets/puzzle.svg" width="49%" alt="8 Puzzle Solver. Same answer from a ninth of the search."></picture></a>
</p>

These figures use real numbers from each project. The details are below, and [all my repositories](https://github.com/BALASUDHAN1807?tab=repositories) are on GitHub.

### Machine learning

**[EchoGesture](https://github.com/BALASUDHAN1807/echogesture)** is a web app for practising 100 American Sign Language words. You sign to the camera and it tells you which word it saw. It turns each video frame into hand and body points, throws the frame away, and predicts the word from the points alone, so no video is stored or sent.
- **Result:** 84.1% correct on 258 real test videos covering 100 words, with a 1.7 MB model
- **Built with:** PyTorch, MediaPipe, ONNX, JavaScript. Made for the Samsung PRISM XR Hackathon 2026
- **Try it:** [open the app](https://echogesture.vercel.app)

**[WaferSense AI](https://github.com/BALASUDHAN1807/WaferSense-AI)** inspects chip packages from a camera image. It finds each chip, measures the defects in millimetres and decides whether the part should pass, be reworked or be scrapped.
- **Result:** 95.1% correct decisions on 307 computer-generated test parts, and 0.948 AUROC for spotting faulty parts in real photos
- **Built with:** YOLO11, U-Net, FastAPI, Streamlit
- **Try it:** [open the demo](https://semiconductor-qc.vercel.app)

**[ClimatePred AI](https://github.com/BALASUDHAN1807/CLIMATEPRED-X)** predicts tomorrow's highest temperature in six Tamil Nadu cities, and shows which factors pushed each prediction up or down. It learned from NASA weather data for 2015 to 2025.
- **Result:** off by 1.0 °C on average. It also beat the simple guess "same as today" in all six cities, each tested without having been trained on
- **Built with:** XGBoost, scikit-learn, SHAP, Gradio. A course project by a team of five
- **Try it:** [open the demo](https://climatepred-ai.onrender.com)

**[SmartHealth AI](https://github.com/BALASUDHAN1807/smart_health_ai)** turns a list of symptoms into a clear report: how urgent it looks, what it could be and what to do next. The code checks the AI's answer first, so chest pain is never marked as routine. It gives information, not a diagnosis.
- **Built with:** Python, Flask, a language model on Groq
- **Try it:** [open the demo](https://smart-health-ai-t1l2.onrender.com)

### Web apps and games

**[KDBank](https://github.com/BALASUDHAN1807/onlinebanking)** is an online bank with accounts, transfers, statements and a staff page. It is built to be safe: two transfers at once cannot overdraw an account, a double click cannot pay twice, and login needs a one-time code. No real money is involved.
- **Built with:** Java 17, Servlets, JSP, MySQL or PostgreSQL, Docker
- **Try it:** [open the demo](https://kdbank-demo.vercel.app)

**[AirGuard TN](https://github.com/BALASUDHAN1807/airguard)** shows live air quality and a 24-hour forecast for all 38 districts of Tamil Nadu, with health advice for children, older people and people with breathing problems.
- **Built with:** Python, Flask, JavaScript, the Open-Meteo air quality API
- **Try it:** [open the demo](https://airguard-sy6i.onrender.com)

**[CAREER//ZERO](https://github.com/BALASUDHAN1807/CAREER-ZERO)** is a placement-prep game. It tracks how well you know each skill, matches the difficulty to you, and brings a topic back just as you start to forget it.
- **Built with:** Python, Pygame, SQLite. Runs in the browser and on Windows, macOS and Linux
- **Try it:** [play it](https://balasudhan1807.github.io/CAREER-ZERO/)

**[8 Puzzle Solver](https://github.com/BALASUDHAN1807/8-puzzle-game)** solves the sliding puzzle with A*, BFS or greedy search, plays back every move and compares the three. On the hardest board, A* looks at about 20,000 positions where BFS needs about 181,000.
- **Built with:** Python, Flask, JavaScript
- **Try it:** [play it](https://8-puzzle-game-nu.vercel.app)

The demos run on free hosting, so the first visit can take up to a minute.

## Skills, and where I used them

- **Computer vision:** YOLO11, U-Net, MediaPipe, OpenCV. Used in WaferSense AI and EchoGesture.
- **Machine learning:** PyTorch, scikit-learn, XGBoost, SHAP, pandas. Used in EchoGesture, WaferSense AI and ClimatePred AI.
- **Python back ends:** Flask, FastAPI. Used in AirGuard TN, SmartHealth AI and WaferSense AI.
- **Java:** Servlets, JSP, JUnit, Maven. Used in KDBank.
- **Databases:** MySQL, PostgreSQL, SQLite. Used in KDBank, WaferSense AI and CAREER//ZERO.
- **Shipping:** Docker, GitHub Actions, Vercel, Render. Used in KDBank, WaferSense AI and AirGuard TN.

I also know C, C++, JavaScript, MongoDB and Linux, and I practise [data structures and algorithms](https://github.com/BALASUDHAN1807/DSA-problems) in Java on LeetCode.

## Activity

<picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/BALASUDHAN1807/BALASUDHAN1807/output/activity-dark.svg"><img src="https://raw.githubusercontent.com/BALASUDHAN1807/BALASUDHAN1807/output/activity.svg" width="100%" alt="My GitHub contributions in the last year, one column for each week"></picture>

## Get in touch

If you have an internship, a hackathon team or a project where my work fits, email me at [rbalasudhan1807@gmail.com](mailto:rbalasudhan1807@gmail.com).

<details>
<summary>How this page is made</summary>
<br>

[`build.py`](build.py) draws every picture here in Python, once for light mode and once for dark. The banner is NASA's daily temperature record for Chennai from 2015 to 2025, the data behind ClimatePred AI. The numbers in the project figures come from each project's own tests and code, and are kept in [`data.json`](data.json). A [GitHub Action](.github/workflows/activity.yml) redraws the activity chart once a day. The letters are [STIX Two](https://github.com/stipub/stixfonts).

</details>
