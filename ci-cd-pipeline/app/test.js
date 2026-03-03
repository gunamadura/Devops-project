/**
 * Simple test suite for the Node.js app.
 * Runs without any external test framework.
 */
const http = require("http");
const app = require("./app");

let server;
let passed = 0;
let failed = 0;

function assert(condition, message) {
    if (condition) {
        console.log(`  ✓ ${message}`);
        passed++;
    } else {
        console.error(`  ✗ ${message}`);
        failed++;
    }
}

function request(path) {
    return new Promise((resolve, reject) => {
        http
            .get(`http://localhost:4000${path}`, (res) => {
                let data = "";
                res.on("data", (chunk) => (data += chunk));
                res.on("end", () =>
                    resolve({ statusCode: res.statusCode, body: data })
                );
            })
            .on("error", reject);
    });
}

async function runTests() {
    server = app.listen(4000);

    console.log("\nRunning tests...\n");

    // Test 1 – Root endpoint
    console.log("GET /");
    const root = await request("/");
    assert(root.statusCode === 200, "responds with 200");
    const body = JSON.parse(root.body);
    assert(body.message.includes("CI/CD"), 'body contains "CI/CD"');

    // Test 2 – Health endpoint
    console.log("GET /health");
    const health = await request("/health");
    assert(health.statusCode === 200, "responds with 200");
    const hb = JSON.parse(health.body);
    assert(hb.status === "healthy", 'status is "healthy"');

    // Summary
    console.log(`\nResults: ${passed} passed, ${failed} failed\n`);
    server.close();
    process.exit(failed > 0 ? 1 : 0);
}

runTests().catch((err) => {
    console.error(err);
    if (server) server.close();
    process.exit(1);
});
