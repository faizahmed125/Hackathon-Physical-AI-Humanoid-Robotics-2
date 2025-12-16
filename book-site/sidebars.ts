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
      id: 'introduction', // book-site/docs/index.md
      label: 'Introduction to Physical AI',
    },
    {
      type: 'category',
      label: 'Module 1: ROS 2 Nervous System',
      items: [
        'module-ros2-basics/create-a-document',
        'module-ros2-basics/create-a-page',
        'module-ros2-basics/markdown-features',
        'module-ros2-basics/congratulations',
      ],
    },
    // Other modules and capstone will follow
  ],
};

export default sidebars;
