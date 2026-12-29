import { existsSync } from "node:fs";
import { Config } from "@remotion/cli/config";

Config.setVideoImageFormat("jpeg");
Config.setOverwriteOutput(true);
Config.setPixelFormat("yuv420p");
Config.setCodec("h264");

// Auto-detect system Chrome on Linux VMs; on macOS/Windows let Remotion resolve Chrome automatically
const envChrome = process.env.REMOTION_BROWSER_EXECUTABLE;
if (envChrome && existsSync(envChrome)) {
  Config.setBrowserExecutable(envChrome);
} else if (existsSync("/usr/bin/google-chrome")) {
  Config.setBrowserExecutable("/usr/bin/google-chrome");
}
