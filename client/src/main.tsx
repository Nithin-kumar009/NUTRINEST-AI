import React from "react";
import ReactDOM from "react-dom/client";
import { RouterProvider, createRouter, createRoute, createBrowserHistory } from "@react-router/dom";
import App from "./App";
import "./index.css";

const router = createRouter([
  createRoute({
    path: "/",
    element: <App />,
  }),
]);

ReactDOM.createRoot(document.getElementById("root")!).render(
  <React.StrictMode>
    <RouterProvider router={router} />
  </React.StrictMode>,
);