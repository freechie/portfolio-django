const path = require("path");
const BundleTracker = require("webpack-bundle-tracker");

module.exports = {
  entry: {
    frontend: "./frontend/src/index.js",
  },
  output: {
    path: path.resolve(__dirname, "frontend/static/frontend/"),
    filename: "[name]-[fullhash].js",
    publicPath: "/static/frontend/",
    clean: true,
  },
  plugins: [
    new BundleTracker({
      path: path.resolve(__dirname, "frontend/static/frontend/"),
      filename: "webpack-stats.json",
    }),
  ],
  module: {
    rules: [
      {
        test: /\.js$/,
        exclude: /node_modules/,
        use: ["babel-loader"],
      },
      {
        test: /\.css$/,
        use: ["style-loader", "css-loader"],
      },
    ],
  },
};
