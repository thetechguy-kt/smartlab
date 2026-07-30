const startBtn = document.getElementById("startBtn");
const stopBtn = document.getElementById("stopBtn");
const status = document.getElementById("status");
const grid = document.getElementById("grid");

startBtn.onclick = async () => {
    await fetch("/start", { method: "POST" });
    status.innerText = "Running";
};

stopBtn.onclick = async () => {
    await fetch("/stop", { method: "POST" });
    status.innerText = "Stopped";
};

const cards = {};

async function refreshScreens() {

    try {

        const response = await fetch("/status");
        const data = await response.json();

        const clients = data.clients || [];

        clients.forEach(pc => {

            if (!cards[pc]) {

                const card = document.createElement("div");
                card.className = "screenCard";

                const title = document.createElement("h3");
                title.innerText = pc;

                const img = document.createElement("img");
                img.src = "/stream/" + pc;
                img.className = "screenImg";

                const fullscreenBtn = document.createElement("button");
                fullscreenBtn.className = "fullscreenBtn";
                fullscreenBtn.innerText = "⛶ Full Screen";

                const exitBtn = document.createElement("button");
                exitBtn.className = "exitFullscreenBtn";
                exitBtn.innerText = "Exit Full Screen";
                exitBtn.style.display = "none";

                fullscreenBtn.onclick = async () => {

                    if (card.requestFullscreen) {
                        await card.requestFullscreen();
                    } else if (card.webkitRequestFullscreen) {
                        await card.webkitRequestFullscreen();
                    }

                };

                exitBtn.onclick = async () => {

                    if (document.fullscreenElement) {
                        await document.exitFullscreen();
                    }

                };

                document.addEventListener("fullscreenchange", () => {

                    if (document.fullscreenElement === card) {

                        exitBtn.style.display = "block";

                    } else {

                        exitBtn.style.display = "none";

                    }

                });

                card.appendChild(title);
                card.appendChild(img);
                card.appendChild(fullscreenBtn);
                card.appendChild(exitBtn);

                grid.appendChild(card);

                cards[pc] = card;

            }

        });

    }

    catch (e) {

        console.log(e);

    }

}

setInterval(refreshScreens, 1000);

refreshScreens();