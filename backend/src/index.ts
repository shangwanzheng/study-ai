import OpenAI from "openai";
const client = new OpenAI({
  baseURL: 'https://api.deepseek.com',
  apiKey: 'sk-f2996a3a71594db1815df5072a78f0d5',
});

const response = await client.responses.create({
  model: "deepseek-flash",
  input: "你好,你是谁?你在哪里?",
});

console.log(response.output_text);