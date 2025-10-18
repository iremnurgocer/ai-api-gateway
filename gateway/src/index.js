import express from "express";
import axios from "axios";
import morgan from "morgan";
import rateLimit from "express-rate-limit";
import fs from "fs";
import path from "path";
import dotenv from "dotenv";
import jwt from "jsonwebtoken";
import { createClient } from "redis";

dotenv.config();

const app = express();
app.use(express.json());

// 🔹 Log dosyasına yaz
const logStream = fs.createWriteStream(path.join("access.log"), { flags: "a" });
app.use(morgan("combined", { stream: logStream }));

// 🔹 Rate limiting (ilk savunma)
const limiter = rateLimit({
    windowMs: 60 * 1000,
    max: 30,
    message: "⏳ Too many requests. Try again later."
});
app.use(limiter);

// 🔹 Redis bağlantısı
const redisClient = createClient({ url: "redis://localhost:6379" });
redisClient.on("error", (err) => console.error("❌ Redis error:", err));
await redisClient.connect();

// 🔹 JWT doğrulama middleware
app.use((req, res, next) => {
    const authHeader = req.headers["authorization"];
    if (!authHeader)
        return res.status(401).json({ message: "Missing token" });

    const token = authHeader.split(" ")[1];
    try {
        jwt.verify(token, process.env.JWT_SECRET || "default_secret");
        next();
    } catch {
        return res.status(403).json({ message: "Invalid or expired token" });
    }
});

// 🔹 Redis tabanlı rate + block kontrolü
app.use(async(req, res, next) => {
    const ip = req.ip;
    const blocked = await redisClient.sIsMember("blocklist", ip);

    if (blocked) {
        return res.status(403).json({ message: "🚫 IP temporarily blocked" });
    }

    const count = await redisClient.incr(ip);
    if (count === 1) await redisClient.expire(ip, 60); // 1 dakika ömrü

    if (count > 50) {
        await redisClient.sAdd("blocklist", ip);
        fs.appendFileSync("blocked.log", `${new Date().toISOString()} AUTO-BLOCK ${ip}\n`);
        return res.status(429).json({ message: "Too many requests, added to blocklist" });
    }

    next();
});

// 🔹 AI servisine bağlan ve risk skorunu al
app.use(async(req, res, next) => {
    try {
        const metadata = {
            ip: req.ip,
            path: req.path,
            user_agent: req.headers["user-agent"] || "unknown",
            request_count: Math.floor(Math.random() * 100)
        };

        const aiResponse = await axios.post("http://ai-service:8000/analyze", metadata);
        const { decision, risk_score } = aiResponse.data;

        if (decision === "block") {
            fs.appendFileSync("blocked.log", `${new Date().toISOString()} BLOCKED ${req.ip} ${req.path} ${risk_score}\n`);
            await redisClient.sAdd("blocklist", req.ip);
            return res.status(403).json({ message: "🚫 Blocked by AI Gateway", risk_score });
        }

        console.log(`✅ Allowed (${req.path}) [risk=${risk_score}]`);
        next();
    } catch (err) {
        console.error("AI service unreachable:", err.message);
        next();
    }
});

// 🔹 Basit test endpoint’i
app.get("/", (req, res) => res.send("✅ AI Gateway is running"));

// 🔹 Sunucu başlat
app.listen(3000, () => console.log("🚀 Gateway running on http://localhost:3000"));