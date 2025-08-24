#!/usr/bin/env python3

import os
import sys
import subprocess
import logging
from pathlib import Path

class SandboxRunner:
    def __init__(self):
        self.sandbox_path = Path(__file__).parent
        self.logger = self._setup_logging()
        
    def _setup_logging(self):
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s'
        )
        return logging.getLogger('sandbox_runner')

    def validate_environment(self):
        """Validate sandbox environment and dependencies"""
        required_dirs = ['tools', 'tests', 'modules']
        for dir in required_dirs:
            path = self.sandbox_path / dir
            path.mkdir(exist_ok=True)
            self.logger.info(f"Validated directory: {path}")
            
    def run_test(self, test_path):
        """Execute a test file in sandbox environment"""
        try:
            result = subprocess.run(
                [sys.executable, str(test_path)],
                capture_output=True,
                text=True,
                check=True
            )
            self.logger.info(f"Test {test_path.name} passed")
            return True
        except subprocess.CalledProcessError as e:
            self.logger.error(f"Test {test_path.name} failed: {e.stderr}")
            return False

    def run_all_tests(self):
        """Run all tests in sandbox/tests directory"""
        test_dir = self.sandbox_path / 'tests'
        test_files = list(test_dir.glob('test_*.py'))
        
        if not test_files:
            self.logger.warning("No tests found in tests directory")
            return True
            
        results = []
        for test_file in test_files:
            results.append(self.run_test(test_file))
            
        return all(results)

    def promote_to_core(self, module_path):
        """Promote tested module to core directory"""
        if not self.run_all_tests():
            self.logger.error("Tests failed, cannot promote to core")
            return False
            
        core_dir = self.sandbox_path.parent / 'core'
        core_dir.mkdir(exist_ok=True)
        
        try:
            dest = core_dir / module_path.name
            with open(module_path, 'r') as src, open(dest, 'w') as dst:
                dst.write(src.read())
            self.logger.info(f"Promoted {module_path.name} to core")
            return True
        except Exception as e:
            self.logger.error(f"Failed to promote {module_path.name}: {e}")
            return False

if __name__ == '__main__':
    runner = SandboxRunner()
    runner.validate_environment()
    if len(sys.argv) > 1:
        module = Path(sys.argv[1])
        if module.exists():
            runner.promote_to_core(module)
        else:
            print(f"Module {module} not found")
    else:
        runner.run_all_tests()