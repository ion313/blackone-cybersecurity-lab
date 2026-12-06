# BlackOne CyberSecurity Lab
Defensive application security toolkit | مختبر أمن التطبيقات الدفاعي

This starter repository contains a local configuration auditor, tests and a remediation guide. Only inspect systems you own or have permission to test. The auditor does not connect to a network, exploit vulnerabilities, or prove that an application is secure.

## Run
```sh
python -m src.audit examples/config.json
python -m unittest discover -s tests
```
## Roadmap
- Static analysis and dependency auditing in CI
- Secure authentication, input validation, authorization and logging examples
- Threat modeling and OWASP ASVS review

References: [OWASP Cheat Sheet Series](https://cheatsheetseries.owasp.org/), [OWASP ASVS](https://owasp.org/www-project-application-security-verification-standard/).
