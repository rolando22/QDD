# Sky microfrontend lookup

Inspect only what the question requires:

- root-config registration and application name;
- single-spa lifecycle exports;
- SystemJS/import-map ownership and environment overrides;
- route/layout activation;
- Vue version, plugin initialization, public path, and build output;
- cross-MFE communication through events or shared state;
- design-system and runtime dependency versions.

Do not assume the local import map matches QA/Stage. Distinguish source
configuration, generated artifacts, and currently deployed routing.
