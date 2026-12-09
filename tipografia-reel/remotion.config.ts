import fs from 'node:fs';
import path from 'node:path';
import {Config} from '@remotion/cli/config';

Config.setVideoImageFormat('png');
Config.setCodec('h264');
Config.setCrf(18);
Config.setPixelFormat('yuv420p');
Config.setMuted(true);
Config.setChromiumMultiProcessOnLinux(true);

// Neste ambiente (sessão em nuvem) o download do Chrome da Remotion é bloqueado e a
// internet só sai por proxy. Se o headless shell local e o proxy existirem, usa o wrapper.
// Na sua máquina nada disso existe e a Remotion usa o Chrome dela normalmente.
const localShell = '/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell';
if (fs.existsSync(localShell) && process.env.HTTPS_PROXY) {
  Config.setBrowserExecutable(path.join(process.cwd(), 'scripts/chrome-via-proxy.sh'));
}
