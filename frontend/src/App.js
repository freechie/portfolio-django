import React from "react";
import { Analytics } from "@vercel/analytics/react";
import Responsive from "./components/Responsive";

const App = () => {
  return (
    <div>
      <Responsive />
      <Analytics />
    </div>
  );
};

export default App;
