// static/js/dashboard.js

const socket = io();

let allStudents = [];
let onlineStudents = {};

/* ================= LIVE DASHBOARD ================= */

socket.on('update_dashboard', (clients) => {

    renderClients(clients);
});

/* ================= ONLINE STUDENTS ================= */

socket.on('online_students', (data) => {

    onlineStudents = data;
    renderOnlineStudents(data);
});

/* ================= RENDER CLIENTS ================= */

function renderClients(data){

    const body = document.getElementById('pcTableBody');

    body.innerHTML = '';

    for(const grno in data){

        const c = data[grno];

        body.innerHTML += `
            <tr>
                <td>${c.pc_name}</td>

                <td>${c.ip}</td>

                <td>${c.student_name}</td>

                <td>
                    ${
                        c.status === "Screen Frozen"
                        ? '<span style="color:white;font-weight:bold;">Screen Frozen</span>'
                        : '<span style="color:#22c55e;font-weight:bold;">Online</span>'
                    }
                </td>

                <td>

                    <button class="shutdown-btn"
                    onclick="sendCommand('${grno}','shutdown')">
                    Shutdown
                    </button>

                    <button class="restart-btn"
                    onclick="sendCommand('${grno}','restart')">
                    Restart
                    </button>

                    <button class="freeze-btn"
                    onclick="sendCommand('${grno}','freeze')">
                    Freeze
                    </button>

                    <button class="unfreeze-btn"
                    onclick="sendCommand('${grno}','unfreeze')">
                    Unfreeze
                    </button>

                    <button class="lock-btn"
                    onclick="sendCommand('${grno}','lock')">
                    Lock
                    </button>

                </td>
            </tr>
        `;
    }
}

/* ================= ONLINE TABLE ================= */

function renderOnlineStudents(data){

    const body = document.getElementById('onlineTableBody');

    body.innerHTML = '';

    for(const grno in data){

        const s = data[grno];

        body.innerHTML += `
            <tr>
                <td>${grno}</td>
                <td>${s.name}</td>
                <td>${s.ip}</td>
                <td>${s.pc_name}</td>
                <td>${s.login_time}</td>
            </tr>
        `;
    }
}

/* ================= SIDEBAR ================= */

const dashboardBtn = document.getElementById('dashboardBtn');
const studentEntryBtn = document.getElementById('studentEntryBtn');
const studentDeleteBtn = document.getElementById('studentDeleteBtn');
const onlineStudentsBtn = document.getElementById('onlineStudentsBtn');

const dashboardSection = document.getElementById('dashboardSection');
const studentEntrySection = document.getElementById('studentEntrySection');
const studentDeleteSection = document.getElementById('studentDeleteSection');
const onlineStudentsSection = document.getElementById('onlineStudentsSection');

dashboardBtn.onclick = () => {

    dashboardSection.style.display = 'block';
    studentEntrySection.style.display = 'none';
    studentDeleteSection.style.display = 'none';
    onlineStudentsSection.style.display = 'none';
};

studentEntryBtn.onclick = () => {

    dashboardSection.style.display = 'none';
    studentEntrySection.style.display = 'block';
    studentDeleteSection.style.display = 'none';
    onlineStudentsSection.style.display = 'none';
};

studentDeleteBtn.onclick = () => {

    dashboardSection.style.display = 'none';
    studentEntrySection.style.display = 'none';
    studentDeleteSection.style.display = 'block';
    onlineStudentsSection.style.display = 'none';
};

onlineStudentsBtn.onclick = () => {

    dashboardSection.style.display = 'none';
    studentEntrySection.style.display = 'none';
    studentDeleteSection.style.display = 'none';
    onlineStudentsSection.style.display = 'block';
};

/* ================= LOAD STUDENTS ================= */

function loadStudents(){

    fetch('/get_students')
    .then(r => r.json())
    .then(data => {

        allStudents = data;

        renderStudents(allStudents);
    });
}

/* ================= RENDER STUDENTS ================= */

function renderStudents(list){

    const body = document.getElementById('studentTableBody');

    body.innerHTML = '';

    list.forEach(s => {

        body.innerHTML += `
            <tr>
                <td>${s.grno}</td>
                <td>${s.name}</td>
            </tr>
        `;
    });
}

/* ================= SEARCH ================= */

document.getElementById('studentSearch')
.addEventListener('input', function(){

    const value = this.value.toLowerCase();

    const filtered = allStudents.filter(s =>

        s.grno.toLowerCase().includes(value) ||
        s.name.toLowerCase().includes(value)
    );

    renderStudents(filtered);
});

/* ================= ADD STUDENT ================= */

function addStudent(){

    const grno = document.getElementById('grno').value;
    const name = document.getElementById('studentName').value;
    const password = document.getElementById('studentPassword').value;

    const msgBox = document.getElementById('addStudentMsg');

    fetch('/add_student', {

        method:'POST',

        headers:{
            'Content-Type':'application/json'
        },

        body: JSON.stringify({
            grno,
            name,
            password
        })
    })

    .then(r => r.json())

    .then(data => {

        if(data.status === 'success'){

            msgBox.innerHTML = "Student Added";
            msgBox.style.color = "#22c55e";

            loadStudents();

        }else if(data.status === 'exists'){

            msgBox.innerHTML = "GR Number Exists";
            msgBox.style.color = "red";

        }else{

            msgBox.innerHTML = "Error";
            msgBox.style.color = "red";
        }
    });
}

/* ================= DELETE STUDENT ================= */

function deleteStudent(){

    const grno = document.getElementById('deleteGrno').value;

    fetch('/delete_student', {

        method:'POST',

        headers:{
            'Content-Type':'application/json'
        },

        body: JSON.stringify({grno})
    })

    .then(r => r.json())

    .then(data => {

        if(data.status === 'deleted'){

            alert("Student Deleted");

            loadStudents();
        }
    });
}

/* ================= BULK IMPORT ================= */

function bulkImport(){

    const fileInput = document.getElementById('excelFile');

    const formData = new FormData();

    formData.append('file', fileInput.files[0]);

    fetch('/bulk_add_students', {

        method:'POST',
        body:formData
    })

    .then(r => r.json())

    .then(data => {

        document.getElementById('importResult').innerHTML =

        "Added: " + data.added +
        "<br>Skipped: " + data.skipped;

        loadStudents();
    });
}

/* ================= TEMPLATE ================= */

function downloadTemplate(){

    window.location.href = "/download_template";
}

/* ================= COMMAND ================= */

function sendCommand(grno, command){

    fetch('/send_command', {

        method:'POST',

        headers:{
            'Content-Type':'application/json'
        },

        body: JSON.stringify({
            grno,
            command
        })
    });
}

/* ================= INIT ================= */

loadStudents();