# Research: Physical AI & Humanoid Robotics Book

This document outlines the key decisions that need to be researched and finalized before proceeding with the detailed implementation of the book's content.

## 1. Target ROS 2 Distribution

- **Decision**: Choose between ROS 2 Humble Hawksbill (LTS) and ROS 2 Iron Irwini (latest).
- **Rationale**: The choice impacts package compatibility, available features, and long-term support for the book's audience. Humble is the current LTS with support until 2027, making it a stable choice. Iron has newer features but a shorter lifespan.
- **Research Tasks**:
  - Investigate any critical features in Iron that are not available in Humble and are relevant to the book's scope (e.g., improvements in `rclpy`, Nav2, MoveIt).
  - Check compatibility of key dependencies (Gazebo, NVIDIA Isaac ROS) with both Humble and Iron.
- **Default Recommendation**: Lean towards **ROS 2 Humble** for its LTS status, which is generally better for educational material that needs to remain stable for a few years.

## 2. NVIDIA Isaac Sim Workflow

- **Decision**: Define the primary recommended workflow for Isaac Sim: on-premise (workstation with RTX GPU) vs. cloud (AWS/Azure with GPU instances).
- **Rationale**: The target audience (students, hackathon participants) may have varying access to hardware. The recommendation will affect setup instructions and performance expectations.
- **Research Tasks**:
  - Document the setup process and prerequisites for both on-premise and cloud-based Isaac Sim.
  - Evaluate the cost-effectiveness of cloud options for a typical student project.
  - Determine if a hybrid workflow (e.g., local development, cloud for heavy simulation) is feasible and worth documenting.
- **Default Recommendation**: The primary workflow will be **on-premise on a local workstation**, as it's the most common setup. Cloud workflows will be mentioned as an alternative for users without powerful local hardware.

## 3. Hardware Configurations

- **Decision**: Specify minimum and recommended hardware configurations for following the book's tutorials.
- **Rationale**: Clear hardware requirements are essential for user success and prevent frustration with underpowered systems. This includes PC specs for simulation and edge hardware for the capstone project.
- **Research Tasks**:
  - Define minimum PC specs (CPU, RAM, GPU) to comfortably run Gazebo and Isaac Sim.
  - Define a recommended "ideal" PC spec for smooth performance.
  - Specify the exact edge hardware for the capstone: Jetson Orin Nano, RealSense D435i, microphone model, and any required actuators/servos.
- **Default Recommendation**:
  - **Minimum**: Intel Core i7 / AMD Ryzen 7, 16GB RAM, NVIDIA RTX 3060.
  - **Recommended**: Intel Core i9 / AMD Ryzen 9, 32GB RAM, NVIDIA RTX 3080 or higher.
  - **Edge**: Jetson Orin Nano Developer Kit, RealSense D435i.

## 4. Docusaurus Structure and Conventions

- **Decision**: Finalize the folder naming convention, sidebar layout, and content structure for the Docusaurus site.
- **Rationale**: A consistent structure is crucial for maintainability and user navigation, aligning with the "Consistency" principle from the constitution.
- **Research Tasks**:
  - Design a logical sidebar structure in `sidebars.js`.
  - Establish a clear mapping between book chapters/modules and the `/docs` folder structure. (e.g., `/docs/module-1-ros2/01-introduction.md`).
  - Create a template or checklist for what each chapter's Markdown file should contain (Overview, Concepts, Code, Exercises, etc.).
- **Default Recommendation**: Follow a numbered, modular structure within the `/docs` folder, like `01-module-ros2/`, `02-module-digital-twin/`, etc.
