# Quickstart: Setting Up the Docusaurus Book Site

This guide provides the essential steps to get the book's Docusaurus website running on your local machine for development and content contribution.

## Prerequisites

- **Node.js**: Version 18.x or later.
- **npm** (or **Yarn**): Included with Node.js.

## 1. Clone the Repository

First, clone the project repository to your local machine.

```bash
git clone <repository-url>
cd <repository-name>\book-site
```

## 2. Install Dependencies

Navigate to the project root and install the necessary Node.js packages defined in `package.json`.

```bash
cd book-site
npm install
```
This command will download Docusaurus and all other required dependencies into the `node_modules` directory.

## 3. Run the Local Development Server

Start the Docusaurus development server. This command builds the site and serves it on a local port, usually `http://localhost:3000`. The server will automatically reload when you make changes to the Markdown files in `book-site/docs` or the React components in `book-site/src`.

```bash
cd book-site
npm run start
```

Once the server is running, you can open a web browser and navigate to `http://localhost:3000` to see the book website.

## 4. Building the Site

To create a static, production-ready build of the website, run the following command. The output will be placed in the `book-site/build` directory.

```bash
cd book-site
npm run build
```
This is useful for testing the final output before deployment.

## 5. Deploying to GitHub Pages

The repository will be configured to automatically build and deploy the site to GitHub Pages when changes are pushed to the `main` branch. You can also trigger a deployment manually using the following command (requires appropriate permissions).

```bash
cd book-site
npm run deploy
```
This command will push the contents of the `book-site/build` directory to the `gh-pages` branch of the repository, which is then served by GitHub Pages.
