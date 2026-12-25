"use strict";
const panel = document.getElementById("chat-panel");
const launcher = document.getElementById("chat-launcher");
const form = document.getElementById("chat-form");
const input = document.getElementById("message-input");
const sendButton = document.getElementById("send-button");
const messages = document.getElementById("messages");
const toast = document.getElementById("toast");
let busy = false;
let toastTimer;

function openChat() {
  panel.hidden = false;
  launcher.setAttribute("aria-expanded", "true");
  input.focus();
}
function closeChat() {
  panel.hidden = true;
  launcher.setAttribute("aria-expanded", "false");
  launcher.focus();
}
function bubble(text, role) {
  const element = document.createElement("div");
  element.className = "bubble " + role;
  element.dir = "auto";
  element.textContent = text;
  messages.appendChild(element);
  messages.scrollTop = messages.scrollHeight;
  return element;
}
async function sendMessage(message) {
  message = message.trim();
  if (!message || busy) return;
  openChat();
  busy = true;
  sendButton.disabled = true;
  bubble(message, "user");
  input.value = "";
  const waiting = bubble("جاري الرد…", "bot");
  try {
    const response = await fetch("/api/chat", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({message})
    });
    const result = await response.json();
    if (!response.ok || typeof result.reply !== "string") throw new Error("Response error");
    waiting.textContent = result.reply;
    waiting.dir = "auto";
  } catch (_) {
    waiting.textContent = "تعذر الاتصال بالخادم. يرجى المحاولة مجدداً.";
  } finally {
    busy = false;
    sendButton.disabled = false;
    messages.scrollTop = messages.scrollHeight;
    if (!panel.hidden) input.focus();
  }
}
launcher.addEventListener("click", () => panel.hidden ? openChat() : closeChat());
document.getElementById("close-chat").addEventListener("click", closeChat);
document.querySelectorAll("[data-open-chat]").forEach(button => button.addEventListener("click", openChat));
document.querySelectorAll("[data-message]").forEach(button => button.addEventListener("click", () => sendMessage(button.dataset.message)));
form.addEventListener("submit", event => {event.preventDefault(); sendMessage(input.value);});
document.addEventListener("keydown", event => {if (event.key === "Escape" && !panel.hidden) closeChat();});
document.querySelectorAll("[data-telegram-not-ready]").forEach(button => button.addEventListener("click", () => {
  toast.textContent = "لم يتم ربط بوت Telegram بعد. أضف اسم البوت إلى ملف الإعدادات.";
  toast.hidden = false;
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => {toast.hidden = true;}, 4500);
}));
