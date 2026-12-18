import { gateCLI } from '../engine/registry-validator.mjs';

gateCLI(['--mode', 'prospective-strict', ...process.argv.slice(2)]);
