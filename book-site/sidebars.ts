import type {SidebarsConfig} from '@docusaurus/plugin-content-docs';

// This runs in Node.js - Don't use client-side code here (browser APIs, JSX...)

/**
 * Creating a sidebar enables you to:
 - create an ordered group of docs
 - render a sidebar for each doc of that group
 - provide next/previous navigation

 The sidebars can be generated from the filesystem, or explicitly defined here.

 Create as many sidebars as you want.
 */
const sidebars: SidebarsConfig = {
  bookSidebar: [
    {
      type: 'doc',
      id: 'introduction',
      label: 'Introduction to Physical AI & Humanoid Robotics',
    },
    {
      type: 'doc',
      id: 'introduction-to-physical-ai',
      label: 'Introduction to Physical AI & Embodied Intelligence',
    },
    {
      type: 'doc',
      id: 'module-1-ros2-nervous-system',
      label: 'Module 1: The Robotic Nervous System (ROS 2)',
    },
    {
      type: 'doc',
      id: 'module-2-digital-twin',
      label: 'Module 2: The Digital Twin (Gazebo & Unity)',
    },
    {
      type: 'doc',
      id: 'module-3-ai-robot-brain',
      label: 'Module 3: The AI-Robot Brain (NVIDIA Isaac™)',
    },
    {
      type: 'doc',
      id: 'module-4-vision-language-action',
      label: 'Module 4: Vision-Language-Action (VLA)',
    },
    {
      type: 'doc',
      id: 'conversational-robotics',
      label: 'Conversational Robotics',
    },
    {
      type: 'doc',
      id: 'capstone-project',
      label: 'Capstone Project: The Autonomous Humanoid',
    },
    {
      type: 'doc',
      id: 'hardware-lab-architecture',
      label: 'Hardware & Lab Architecture',
    },
    {
      type: 'doc',
      id: 'cloud-on-prem-physical-ai',
      label: 'Cloud vs On-Prem Physical AI Labs',
    },
    {
      type: 'doc',
      id: 'learning-outcomes-assessments',
      label: 'Learning Outcomes & Assessments',
    },
  ],
};

export default sidebars;
