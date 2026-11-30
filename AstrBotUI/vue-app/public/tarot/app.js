const express = require("express");
const dotenv = require("dotenv");
const cardRoutes = require("./routes/cardRoutes"); // Import modular route handlers
const errorHandler = require("./middlewares/errorHandler"); // Import error handling middleware

dotenv.config();
const app = express();
const port = process.env.PORT || 3000; // Use a default port if PORT environment variable is not defined

app.use(express.json());

// Serve static files
app.use("/tarotdeck", express.static("images"));

// Mount the cardRoutes router
app.use("/cards", cardRoutes);

// DeepSeek API Proxy
app.post("/api/deepseek", async (req, res) => {
  try {
    const { prompt } = req.body;
    const apiKey = process.env.DEEPSEEK_API_KEY;
    if (!apiKey) {
      return res.status(500).json({ error: "DEEPSEEK_API_KEY is not configured" });
    }
    
    const response = await fetch("https://api.deepseek.com/v1/chat/completions", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "Authorization": `Bearer ${apiKey}`
      },
      body: JSON.stringify({
        model: "deepseek-chat",
        messages: [
          {
            role: "system",
            content: "你是一位神秘的塔罗占卜师，名为'虚空先知'。用诗意、深邃的中文进行解读。"
          },
          {
            role: "user",
            content: prompt
          }
        ],
        temperature: 0.8,
        max_tokens: 500
      })
    });

    if (!response.ok) {
      throw new Error(`DeepSeek API error: ${response.status}`);
    }

    const data = await response.json();
    const aiResponse = data.choices[0].message.content;
    
    res.json({ response: aiResponse });
  } catch (error) {
    console.error("DeepSeek API Error:", error);
    res.status(500).json({ 
      error: "AI服务暂时不可用",
      message: error.message 
    });
  }
});

// Serve index-new.html as the main page (modular version with dealing animation)
app.get("/", (req, res) => {
  res.sendFile(__dirname + "/index-new.html");
});

// Serve AETHERIA interface
app.get("/aetheria", (req, res) => {
  res.sendFile(__dirname + "/index-aetheria.html");
});

// Serve other static files (but not root to avoid conflict)
app.use(express.static(".", { index: false }));

// Handle errors using the errorHandler middleware
app.use(errorHandler);

app.listen(port, () => {
  console.log(`Server is running on port ${port}`);
  console.log(`Original 3D Interface: http://localhost:${port}/`);
  console.log(`AETHERIA Interface: http://localhost:${port}/aetheria`);
});
