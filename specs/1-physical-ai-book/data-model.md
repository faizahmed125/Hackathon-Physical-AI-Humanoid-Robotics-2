# Data Model: Physical AI & Humanoid Robotics Book

This document defines the core data entities for the book project. As this is a content-focused project, the "data model" refers to the structure and organization of the content itself.

## 1. Book

The top-level entity representing the entire Docusaurus website.

- **Attributes**:
  - `title`: The main title of the book.
  - `tagline`: A short subtitle or description.
  - `url`: The final deployment URL on GitHub Pages.
  - `favicon`: Path to the site's favicon.
- **Relationships**:
  - Has many `Modules`.
  - Has many `Chapters`.

## 2. Module

A logical grouping of chapters that represents a major part of the learning journey.

- **Attributes**:
  - `title`: The name of the module (e.g., "Module 1: The Robotic Nervous System (ROS 2)").
  - `description`: A brief summary of what the module covers.
- **Relationships**:
  - Belongs to a `Book`.
  - Has many `Chapters`.
- **Example**: The "NVIDIA Isaac" module contains chapters on perception, navigation, and VSLAM.

## 3. Chapter

A single Markdown file representing a specific topic, tutorial, or concept.

- **Attributes**:
  - `id`: A unique identifier used for navigation (e.g., `ros2-introduction`).
  - `title`: The display title of the chapter.
  - `sidebar_label`: A shorter label for the navigation sidebar.
  - `content`: The full Markdown content of the chapter.
- **Relationships**:
  - Belongs to a `Module`.
  - May have many `Code Examples`.
  - May have many `Diagrams`.

## 4. Code Example

A runnable piece of code associated with a tutorial in a chapter.

- **Attributes**:
  - `filename`: The name of the code file (e.g., `hello_world.py`).
  - `path`: The location of the file within the `/examples` directory.
  - `language`: The programming language of the code (e.g., Python, C++, Bash).
  - `description`: A brief explanation of what the code does.
- **Relationships**:
  - Embedded within or linked from a `Chapter`.

## 5. Diagram

A visual representation of a concept, architecture, or workflow.

- **Attributes**:
  - `filename`: The name of the image file (e.g., `ros-architecture.png`).
  - `path`: The location of the file within the `/static/img` directory.
  - `alt_text`: A description of the image for accessibility.
  - `caption`: A descriptive caption displayed below the image.
- **Relationships**:
  - Embedded within a `Chapter`.
