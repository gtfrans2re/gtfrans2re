<p align="center">
  <img src="assets/banner.jpg" alt="Robotics & Physical AI Sketchbook Banner" width="100%" />
</p>

## 🤖 Francois Gonothi Toure (`gtfrans2re`)

Hello! 👋 I'm **Gonothi**, a Robotics & Physical AI engineer, researcher, and open-source contributor based in **Montreal, Canada** 🇨🇦 (English / Français).

I build autonomous systems that survive the real world—from low-level embedded C++/UART interfaces and 5.5W edge-AI robots to 3D perception, closed-loop VLAs, and parallel GPU reinforcement learning. Most of my work targets the **Sim2Real / lab-to-field deployment gap**: getting vision, tracking, and control models to run reliably under real hardware, latency, and power constraints.

I hold an **M.Sc. in Computer Science (AI, Distinction)** from UQAM and a **B.Sc. (Hons) in Electronics (Robotics)** from Sharda University, with first-authored papers in **IEEE TAFE, NEWCAS, and AICAS (2026)** and open-source contributions to **ROS 2, Open-RMF, PerceptionMetrics, Fedora, and RamaLama**.

[![LinkedIn](https://img.shields.io/badge/LinkedIn-0A66C2?style=flat&logo=linkedin&logoColor=white)](https://www.linkedin.com/in/gtfrans2re/)
[![Google Scholar](https://img.shields.io/badge/Google_Scholar-4285F4?style=flat&logo=googlescholar&logoColor=white)](https://scholar.google.com/citations?user=nx31zVIAAAAJ&hl=en)
[![ORCID](https://img.shields.io/badge/ORCID-A6CE39?style=flat&logo=orcid&logoColor=white)](https://orcid.org/0009-0001-6994-6975)
[![IEEE](https://img.shields.io/badge/IEEE_Xplore-00629B?style=flat&logo=ieee&logoColor=white)](https://ieeexplore.ieee.org/author/357204398662624)
[![Fedora](https://img.shields.io/badge/Fedora_Forge-51A2DA?style=flat&logo=fedora&logoColor=white)](https://forge.fedoraproject.org/gtfrans2re/)
[![LeetCode](https://img.shields.io/badge/LeetCode-FFA116?style=flat&logo=leetcode&logoColor=black)](https://leetcode.com/u/gtfrans2re/)

---

### 🎞️ Systems in Motion

<p align="center">
  <img src="assets/fig1-perception-swarm.svg" width="32%" alt="LiDAR and Kalman Tracking" />
  <img src="assets/fig2-vla-loop.svg" width="32%" alt="Closed-Loop 5-DOF VLA" />
  <img src="assets/fig3-humanoid-rl.svg" width="32%" alt="Humanoid RL Benchmarks" />
</p>

---

### 🧠 Physical AI & Robotics Stack

- **ML & Physical AI:** `PyTorch` · `JAX` · `TensorFlow` · `VLA` · `VLM` · `Multimodal AI` · `RL (PPO, SAC)` · `Imitation Learning` · `Sim2Real` · `RAG` · `STT & TTS`
- **Perception & Edge AI:** `2D/3D Object Detection` · `Tracking (Kalman, Hungarian)` · `Instance Segmentation` · `Stereo Depth` · `Camera Geometry & Calibration` · `YOLO` · `OpenCV` · `MediaPipe` · `NCNN` · `ARM NEON (FP16/INT8)` · `Raspberry Pi` · `Arduino`
- **Robotics & Simulation:** `ROS 2 (Jazzy)` · `Nav2` · `SLAM` · `Trajectory Optimization` · `LiDAR-RGB Fusion` · `MuJoCo` · `Brax` · `Isaac Sim` · `Gazebo` · `PyBullet` · `ARGoS`
- **Languages & Infra:** `Python` · `C++ (C++17)` · `C` · `Rust` · `Linux (Fedora/Ubuntu)` · `Shell` · `Git` · `Docker` · `CI/CD` · `ZeroMQ` · `REST APIs` · `SQLite` · `UART` · `Ray` · `Kafka` · `Spark` · `MLflow` · `Airflow` · `GCP` · `AWS`

---

### 🛠️ Selected Open-Source Projects

| | 📦 Project | 👐 Description | ⭐ Stars |
| :--- | :--- | :--- | :---: |
| 🐄 | [**cowbot**](https://github.com/gtfrans2re/cowbot) | Energy-efficient edge-AI mobile robot (ROS 2 Jazzy, YOLOv11n via NCNN on ARM NEON/FP16, 5.5W draw, LiDAR+RGB SLAM) | ![Stars](https://img.shields.io/github/stars/gtfrans2re/cowbot?style=flat) |
| 💡 | [**lumen-vla**](https://github.com/gtfrans2re/lumen-vla) | Local closed-loop 5-DOF VLA lamp agent in PyBullet (ZeroMQ, MediaPipe, faster-whisper, Qwen2.5-1.5B, Moondream VLM verification) | ![Stars](https://img.shields.io/github/stars/gtfrans2re/lumen-vla?style=flat) |
| 🏃 | [**pai-robotics-lab**](https://github.com/gtfrans2re/pai-robotics-lab) | Humanoid locomotion RL benchmarks: PPO vs. SAC on MuJoCo/CPU & 2,048 parallel envs on Brax-JAX/GPU | ![Stars](https://img.shields.io/github/stars/gtfrans2re/pai-robotics-lab?style=flat) |
| 👀 | [**fovea-track**](https://github.com/gtfrans2re/fovea-track) | Active-vision attention & 30 Hz head control (BlazeFace, 2D Kalman tracker, Hungarian matching, pinhole geometry) | ![Stars](https://img.shields.io/github/stars/gtfrans2re/fovea-track?style=flat) |
| 📦 | [**realsense-3d-bin-perception**](https://github.com/gtfrans2re/realsense-3d-bin-perception) | Edge 3D object detection & stereo depth fusion (MobileNet-SSD + RealSense D421 on RPi 4B + ROS 2 Jazzy) | ![Stars](https://img.shields.io/github/stars/gtfrans2re/realsense-3d-bin-perception?style=flat) |
| 🛣️ | [**roadsense-obstacle-perception**](https://github.com/gtfrans2re/roadsense-obstacle-perception) | Real-time 10-class urban road obstacle detector (YOLOv11m, 21,548 images, 0.805 mAP@0.5) + dashcam inference | ![Stars](https://img.shields.io/github/stars/gtfrans2re/roadsense-obstacle-perception?style=flat) |
| 🐝 | [**swarm_robotics_assessment**](https://github.com/gtfrans2re/swarm_robotics_assessment) | Decentralized C++ vector-summation obstacle avoidance for 10-robot swarm simulation in ARGoS | ![Stars](https://img.shields.io/github/stars/gtfrans2re/swarm_robotics_assessment?style=flat) |
| 🧪 | [**gram-label-noise**](https://github.com/gtfrans2re/gram-label-noise) | Minimal PyTorch reimplementation of GRAM probing correlated label-noise leakage in modular pretraining | ![Stars](https://img.shields.io/github/stars/gtfrans2re/gram-label-noise?style=flat) |

---

### 📄 Selected Publications (2026)
- **IEEE AICAS 2026:** [Embedded AI Architecture Evaluation for in-Barn Real-Time Mastitis Detection at the Edge](https://doi.org/10.1109/AICAS69579.2026.11761722)
- **IEEE NEWCAS 2026:** [Cowbot: An Energy-Efficient Edge AI Robotic System for Real-Time Dairy Health Monitoring](https://doi.org/10.1109/NewCAS64543.2026.11674023)
- **IEEE TAFE 2026 (Journal):** [Farm-Scale Autonomous Welfare Monitoring: A Systematic Review of Robotics and Multimodal AI](https://doi.org/10.1109/TAFE.2026.3687491)
- **M.Sc. Thesis (UQAM):** [Autonomous Robotic System with Semantic Perception for Clinical Mastitis Detection in Dairy Cows](https://archipel.uqam.ca/20365/)

---

### 📈 Stats
![Top Langs](https://github-readme-stats.vercel.app/api/top-langs/?username=gtfrans2re&layout=compact&theme=transparent)
![GitHub Stats](https://github-readme-stats.vercel.app/api/github-readme-stats/?username=gtfrans2re&show_icons=true&theme=transparent)
