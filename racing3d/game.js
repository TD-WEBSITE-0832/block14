// 3D Car Racing Game
let scene, camera, renderer;
let car, road, obstacles = [], coins = [];
let score = 0, speed = 0, gameRunning = false;
let carX = 0, targetCarX = 0;
let roadSpeed = 0.5;
let frameId;

// Initialize Three.js
function init() {
    // Scene
    scene = new THREE.Scene();
    scene.fog = new THREE.Fog(0x1e3c72, 20, 100);
    
    // Camera
    camera = new THREE.PerspectiveCamera(60, window.innerWidth / window.innerHeight, 0.1, 1000);
    camera.position.set(0, 5, 10);
    camera.lookAt(0, 0, -10);
    
    // Renderer
    renderer = new THREE.WebGLRenderer({ canvas: document.getElementById('gameCanvas'), antialias: true });
    renderer.setSize(window.innerWidth, window.innerHeight);
    renderer.setClearColor(0x1e3c72);
    renderer.shadowMap.enabled = true;
    
    // Lights
    const ambientLight = new THREE.AmbientLight(0xffffff, 0.6);
    scene.add(ambientLight);
    
    const dirLight = new THREE.DirectionalLight(0xffffff, 0.8);
    dirLight.position.set(10, 20, 10);
    dirLight.castShadow = true;
    scene.add(dirLight);
    
    // Create road
    createRoad();
    
    // Create car
    createCar();
    
    // Event listeners
    window.addEventListener('resize', onWindowResize);
    document.getElementById('startBtn').addEventListener('click', startGame);
    document.getElementById('restartBtn').addEventListener('click', restartGame);
    
    // Touch controls
    const leftBtn = document.getElementById('leftBtn');
    const rightBtn = document.getElementById('rightBtn');
    
    leftBtn.addEventListener('touchstart', (e) => { e.preventDefault(); moveLeft(); });
    leftBtn.addEventListener('mousedown', moveLeft);
    rightBtn.addEventListener('touchstart', (e) => { e.preventDefault(); moveRight(); });
    rightBtn.addEventListener('mousedown', moveRight);
    
    // Keyboard controls
    document.addEventListener('keydown', handleKeyDown);
    
    animate();
}

function createRoad() {
    // Road geometry
    const roadGeometry = new THREE.PlaneGeometry(20, 200);
    const roadMaterial = new THREE.MeshLambertMaterial({ color: 0x333333 });
    road = new THREE.Mesh(roadGeometry, roadMaterial);
    road.rotation.x = -Math.PI / 2;
    road.receiveShadow = true;
    scene.add(road);
    
    // Road lines
    for (let i = -8; i <= 8; i += 4) {
        if (i === 0) continue;
        const lineGeometry = new THREE.PlaneGeometry(0.3, 200);
        const lineMaterial = new THREE.MeshBasicMaterial({ color: 0xffffff });
        const line = new THREE.Mesh(lineGeometry, lineMaterial);
        line.rotation.x = -Math.PI / 2;
        line.position.set(i, 0.01, 0);
        scene.add(line);
    }
    
    // Side barriers
    const barrierGeometry = new THREE.BoxGeometry(1, 2, 200);
    const barrierMaterial = new THREE.MeshLambertMaterial({ color: 0xff0000 });
    
    const leftBarrier = new THREE.Mesh(barrierGeometry, barrierMaterial);
    leftBarrier.position.set(-10.5, 1, 0);
    scene.add(leftBarrier);
    
    const rightBarrier = new THREE.Mesh(barrierGeometry, barrierMaterial);
    rightBarrier.position.set(10.5, 1, 0);
    scene.add(rightBarrier);
}

function createCar() {
    car = new THREE.Group();
    
    // Damas body - keng va baland
    const bodyGeometry = new THREE.BoxGeometry(2.8, 1.2, 5.5);
    const bodyMaterial = new THREE.MeshPhongMaterial({ color: 0xC0C0C0, shininess: 80 }); // Silver color
    const body = new THREE.Mesh(bodyGeometry, bodyMaterial);
    body.position.y = 1.0;
    body.castShadow = true;
    car.add(body);
    
    // Damas roof - baland
    const roofGeometry = new THREE.BoxGeometry(2.4, 0.8, 3);
    const roofMaterial = new THREE.MeshPhongMaterial({ color: 0xA0A0A0 });
    const roof = new THREE.Mesh(roofGeometry, roofMaterial);
    roof.position.y = 2.0;
    roof.position.z = -0.5;
    car.add(roof);
    
    // Windshield
    const windshieldGeometry = new THREE.BoxGeometry(2.2, 0.6, 0.1);
    const windshieldMaterial = new THREE.MeshPhongMaterial({ color: 0x87CEEB, transparent: true, opacity: 0.7 });
    const windshield = new THREE.Mesh(windshieldGeometry, windshieldMaterial);
    windshield.position.y = 1.8;
    windshield.position.z = 0.8;
    windshield.rotation.x = -0.2;
    car.add(windshield);
    
    // Side windows
    const sideWindowGeometry = new THREE.BoxGeometry(2.5, 0.5, 2.5);
    const sideWindow = new THREE.Mesh(sideWindowGeometry, windshieldMaterial);
    sideWindow.position.y = 1.8;
    sideWindow.position.z = -0.5;
    car.add(sideWindow);
    
    // Wheels - katta Damas g'ildiraklari
    const wheelGeometry = new THREE.CylinderGeometry(0.5, 0.5, 0.4, 16);
    const wheelMaterial = new THREE.MeshLambertMaterial({ color: 0x1a1a1a });
    const rimMaterial = new THREE.MeshPhongMaterial({ color: 0x888888 });
    
    const wheelPositions = [
        [-1.4, 0.5, 1.8],
        [1.4, 0.5, 1.8],
        [-1.4, 0.5, -1.8],
        [1.4, 0.5, -1.8]
    ];
    
    wheelPositions.forEach(pos => {
        const wheelGroup = new THREE.Group();
        const wheel = new THREE.Mesh(wheelGeometry, wheelMaterial);
        wheel.rotation.z = Math.PI / 2;
        wheelGroup.add(wheel);
        
        // Rim
        const rimGeometry = new THREE.CylinderGeometry(0.3, 0.3, 0.42, 8);
        const rim = new THREE.Mesh(rimGeometry, rimMaterial);
        rim.rotation.z = Math.PI / 2;
        wheelGroup.add(rim);
        
        wheelGroup.position.set(...pos);
        car.add(wheelGroup);
    });
    
    // Headlights - dumaloq
    const headlightGeometry = new THREE.CylinderGeometry(0.25, 0.25, 0.15, 16);
    const headlightMaterial = new THREE.MeshBasicMaterial({ color: 0xffffee });
    
    const leftLight = new THREE.Mesh(headlightGeometry, headlightMaterial);
    leftLight.rotation.x = Math.PI / 2;
    leftLight.position.set(-0.9, 1.0, 2.8);
    car.add(leftLight);
    
    const rightLight = new THREE.Mesh(headlightGeometry, headlightMaterial);
    rightLight.rotation.x = Math.PI / 2;
    rightLight.position.set(0.9, 1.0, 2.8);
    car.add(rightLight);
    
    // Taillights
    const taillightMaterial = new THREE.MeshBasicMaterial({ color: 0xff0000 });
    const leftTail = new THREE.Mesh(headlightGeometry, taillightMaterial);
    leftTail.rotation.x = Math.PI / 2;
    leftTail.position.set(-0.9, 1.0, -2.8);
    car.add(leftTail);
    
    const rightTail = new THREE.Mesh(headlightGeometry, taillightMaterial);
    rightTail.rotation.x = Math.PI / 2;
    rightTail.position.set(0.9, 1.0, -2.8);
    car.add(rightTail);
    
    // Bumper - oldi
    const bumperGeometry = new THREE.BoxGeometry(2.9, 0.3, 0.3);
    const bumperMaterial = new THREE.MeshPhongMaterial({ color: 0x808080 });
    const frontBumper = new THREE.Mesh(bumperGeometry, bumperMaterial);
    frontBumper.position.set(0, 0.5, 2.8);
    car.add(frontBumper);
    
    // Bumper - orqa
    const rearBumper = new THREE.Mesh(bumperGeometry, bumperMaterial);
    rearBumper.position.set(0, 0.5, -2.8);
    car.add(rearBumper);
    
    // Logo placeholder
    const logoGeometry = new THREE.CircleGeometry(0.15, 16);
    const logoMaterial = new THREE.MeshBasicMaterial({ color: 0xFFD700 });
    const logo = new THREE.Mesh(logoGeometry, logoMaterial);
    logo.position.set(0, 1.0, 2.76);
    car.add(logo);
    
    car.position.set(0, 0, 5);
    scene.add(car);
}

function createObstacle() {
    const obstacle = new THREE.Group();
    
    // Random obstacle type
    const type = Math.random();
    let geometry, material;
    
    if (type < 0.5) {
        // Rock
        geometry = new THREE.DodecahedronGeometry(1);
        material = new THREE.MeshLambertMaterial({ color: 0x666666 });
    } else {
        // Barrier
        geometry = new THREE.BoxGeometry(2, 1.5, 0.5);
        material = new THREE.MeshLambertMaterial({ color: 0xff6600 });
    }
    
    const mesh = new THREE.Mesh(geometry, material);
    mesh.castShadow = true;
    obstacle.add(mesh);
    
    // Random position on road
    const lane = Math.floor(Math.random() * 4) - 1.5;
    obstacle.position.set(lane * 4, 0.75, -80);
    
    scene.add(obstacle);
    obstacles.push(obstacle);
}

function createCoin() {
    const coin = new THREE.Group();
    
    const geometry = new THREE.CylinderGeometry(0.5, 0.5, 0.1, 16);
    const material = new THREE.MeshPhongMaterial({ color: 0xffd700, shininess: 100 });
    const mesh = new THREE.Mesh(geometry, material);
    mesh.rotation.x = Math.PI / 2;
    coin.add(mesh);
    
    const lane = Math.floor(Math.random() * 4) - 1.5;
    coin.position.set(lane * 4, 1, -80);
    
    scene.add(coin);
    coins.push(coin);
}

function moveLeft() {
    if (!gameRunning) return;
    targetCarX = Math.max(targetCarX - 4, -8);
}

function moveRight() {
    if (!gameRunning) return;
    targetCarX = Math.min(targetCarX + 4, 8);
}

function handleKeyDown(event) {
    if (!gameRunning) return;
    const key = event.key.toLowerCase();
    if (key === 'arrowleft' || key === 'a') moveLeft();
    if (key === 'arrowright' || key === 'd') moveRight();
    if (key === 'w' || key === 'arrowup') accelerate();
    if (key === 's' || key === 'arrowdown') brake();
}

function accelerate() {
    if (!gameRunning) return;
    speed = Math.min(speed + 5, 200);
    roadSpeed = 0.5 + (speed / 200) * 0.5;
}

function brake() {
    if (!gameRunning) return;
    speed = Math.max(speed - 10, 20);
    roadSpeed = 0.5 + (speed / 200) * 0.5;
}

function startGame() {
    document.getElementById('startScreen').style.display = 'none';
    gameRunning = true;
    score = 0;
    speed = 60;
    roadSpeed = 0.5;
    updateUI();
}

function restartGame() {
    // Clear obstacles and coins
    obstacles.forEach(obs => scene.remove(obs));
    coins.forEach(coin => scene.remove(coin));
    obstacles = [];
    coins = [];
    
    // Reset car
    carX = 0;
    targetCarX = 0;
    car.position.x = 0;
    
    // Reset game state
    document.getElementById('gameOver').style.display = 'none';
    gameRunning = true;
    score = 0;
    speed = 60;
    roadSpeed = 0.5;
    updateUI();
}

function gameOver() {
    gameRunning = false;
    document.getElementById('finalScore').textContent = score;
    document.getElementById('gameOver').style.display = 'block';
}

function updateUI() {
    document.getElementById('score').textContent = `Score: ${score}`;
    document.getElementById('speed').textContent = `Speed: ${Math.floor(speed)} km/h`;
}

function checkCollisions() {
    const carBox = new THREE.Box3().setFromObject(car);
    
    // Check obstacle collisions
    for (let i = obstacles.length - 1; i >= 0; i--) {
        const obstacleBox = new THREE.Box3().setFromObject(obstacles[i]);
        if (carBox.intersectsBox(obstacleBox)) {
            gameOver();
            return;
        }
    }
    
    // Check coin collisions
    for (let i = coins.length - 1; i >= 0; i--) {
        const coinBox = new THREE.Box3().setFromObject(coins[i]);
        if (carBox.intersectsBox(coinBox)) {
            score += 50;
            scene.remove(coins[i]);
            coins.splice(i, 1);
            updateUI();
        }
    }
}

function animate() {
    frameId = requestAnimationFrame(animate);
    
    if (gameRunning) {
        // Smooth car movement
        carX += (targetCarX - carX) * 0.1;
        car.position.x = carX;
        
        // Increase speed gradually
        speed = Math.min(speed + 0.05, 200);
        roadSpeed = 0.5 + (speed / 200) * 0.5;
        
        // Spawn obstacles
        if (Math.random() < 0.02) createObstacle();
        if (Math.random() < 0.01) createCoin();
        
        // Move obstacles
        for (let i = obstacles.length - 1; i >= 0; i--) {
            obstacles[i].position.z += roadSpeed;
            if (obstacles[i].position.z > 10) {
                scene.remove(obstacles[i]);
                obstacles.splice(i, 1);
                score += 10;
            }
        }
        
        // Move coins
        for (let i = coins.length - 1; i >= 0; i--) {
            coins[i].position.z += roadSpeed;
            coins[i].rotation.z += 0.05;
            if (coins[i].position.z > 10) {
                scene.remove(coins[i]);
                coins.splice(i, 1);
            }
        }
        
        // Animate road
        road.position.z = (road.position.z + roadSpeed) % 10;
        
        // Check collisions
        checkCollisions();
        
        updateUI();
    }
    
    renderer.render(scene, camera);
}

function onWindowResize() {
    camera.aspect = window.innerWidth / window.innerHeight;
    camera.updateProjectionMatrix();
    renderer.setSize(window.innerWidth, window.innerHeight);
}

// Start
init();
