sed -i 's/if text == "gay":/if text in ["gay", "\/gay"]:/g' ~/morning_bot/main.py
sudo systemctl restart tgbot
