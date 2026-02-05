#!/usr/bin/env bun
import { $ } from "bun";
import { readdir } from "node:fs/promises";
import { join } from "node:path";
import { parseArgs, styleText } from "node:util";

// --- Logger Setup ---
const logger = {
  info: (msg: string) => console.log(`${styleText("cyan", "ℹ")} ${msg}`),
  exec: (msg: string) => console.log(`${styleText("magenta", "⚙")} ${msg}`),
  success: (msg: string) => console.log(`${styleText("green", "✔")} ${msg}`),
  warn: (msg: string) => console.log(`${styleText("yellow", "⚠")} ${msg}`),
  error: (msg: string) => console.error(`${styleText("red", "✖")} ${msg}`),
  dim: (msg: string) => console.log(styleText("gray", `  ${msg}`)),
};

// --- Types ---
type Config = { 
  registry: string; 
  tag: string; 
  rootDir: string; 
  push: boolean; // 新增标志
};
type Project = { name: string; path: string };
type Task = { project: Project; tags: string[] };

// --- Pure Functions ---

function getHelpMessage(): string {
  return `
Usage: bun build.ts -r <IP:PORT> -t <VERSION> [OPTIONS]

Options:
  -r, --registry  Target internal Docker registry (Required)
  -t, --tag       User specified tag version (Required)
  -p, --push      Push images to registry after build (Default: false)
  -h, --help      Show this help message
`;
}

function getConfig(): Config | null {
  try {
    const { values } = parseArgs({
      args: Bun.argv,
      options: {
        registry: { type: "string", short: "r" },
        tag: { type: "string", short: "t" },
        push: { type: "boolean", short: "p" }, // 解析 push 参数
        help: { type: "boolean", short: "h" },
      },
      strict: true,
      allowPositionals: true,
    });

    if (values.help || !values.registry || !values.tag) return null;

    return {
      registry: values.registry,
      tag: values.tag,
      push: values.push ?? false, // 默认为 false
      rootDir: import.meta.dir,
    };
  } catch {
    return null;
  }
}

async function findDockerProjects(rootDir: string): Promise<Project[]> {
  const entries = await readdir(rootDir, { withFileTypes: true });
  
  const checks = entries
    .filter((e) => e.isDirectory())
    .map(async (dir) => {
      const path = join(rootDir, dir.name);
      const hasFile = await Bun.file(join(path, "Dockerfile")).exists();
      return hasFile ? { name: dir.name, path } : null;
    });

  const results = await Promise.all(checks);
  return results.filter((p): p is Project => p !== null);
}

function createBuildTask(project: Project, config: Config): Task {
  const { registry, tag } = config;
  const { name } = project;

  const internalImage = `${registry}/pqc/${name}`;
  const hubImage = `docker.io/jlzhjp/pqc-${name}`;

  return {
    project,
    tags: [
      `${internalImage}:${tag}`,
      `${internalImage}:latest`,
      `${hubImage}:${tag}`,
      `${hubImage}:latest`,
    ],
  };
}

// --- Side Effects ---

async function executeTask(task: Task, shouldPush: boolean) {
  const { project, tags } = task;
  const timerLabel = `Task: ${project.name}`;
  
  console.time(timerLabel);
  logger.info(`Target: ${project.name}`);

  try {
    const tagFlags = tags.flatMap((t) => ["-t", t]);

    logger.exec(`Building images...`);
    await $`podman build ${tagFlags} ${project.path}`.quiet();

    if (shouldPush) {
      logger.exec(`Pushing images...`);
      for (const tag of tags) {
        logger.dim(`-> ${tag}`);
        if (tag.startsWith("10.")) {
          await $`podman push --tls-verify=false ${tag}`.quiet();
        } else {
          await $`podman push ${tag}`.quiet();
        }
      }
    } else {
      logger.dim(`Skipping push (use --push to enable)`);
    }

    logger.success(`Completed: ${project.name}`);
  } catch (err) {
    logger.error(`Failed to process ${project.name}`);
    console.error(err);
  } finally {
    console.timeEnd(timerLabel);
    console.log(""); 
  }
}

// --- Main ---

async function main() {
  const config = getConfig();
  if (!config) {
    console.log(getHelpMessage());
    process.exit(1);
  }

  logger.info(`Registry: ${config.registry}`);
  logger.info(`Version : ${config.tag}`);
  logger.info(`Mode    : ${config.push ? "Build & Push" : "Build Only"}`);
  console.log("-".repeat(40));

  const projects = await findDockerProjects(config.rootDir);
  
  if (projects.length === 0) {
    logger.warn("No projects found.");
    process.exit(0);
  }

  const tasks = projects.map(p => createBuildTask(p, config));

  for (const task of tasks) {
    // 将 config.push 传入 executeTask
    await executeTask(task, config.push);
  }

  console.log("-".repeat(40));
  logger.success("All tasks finished.");
}

await main();