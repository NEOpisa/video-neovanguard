import {Config} from '@remotion/cli/config';
import {cpus} from 'node:os';

Config.setVideoImageFormat('jpeg');
Config.setConcurrency(Math.max(1, Math.floor(cpus().length * 0.75))); // sobra núcleo: o PC continua usável
Config.setCodec('h264');
