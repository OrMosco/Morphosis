# Dalus MEP Web Viewer

A 3D MEP (Mechanical, Electrical, Plumbing) systems viewer built with React, Three.js, and Vite. It computes corridor paths, branches, and clash detection and renders the results in an interactive 3D scene.

## 🌐 Live Demo

**<https://OrMosco.github.io/Morphosis/>**

## Prerequisites

- [Node.js](https://nodejs.org/) v18 or later
- npm (included with Node.js)

## Getting Started

```bash
# Navigate to the dalus-web directory
cd dalus-web

# Install dependencies
npm install

# Start the development server (opens http://localhost:3000)
npm run dev
```

## Available Scripts

| Command           | Description                                  |
| ----------------- | -------------------------------------------- |
| `npm run dev`     | Start the Vite dev server on port 3000       |
| `npm run build`   | Type-check with TypeScript and build for production |
| `npm run preview` | Preview the production build locally         |

## Tech Stack

- **React 19** – UI framework
- **Three.js** / **React Three Fiber** / **Drei** – 3D rendering
- **TypeScript** – Type safety
- **Vite** – Build tool and dev server
