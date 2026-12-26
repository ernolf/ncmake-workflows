<!--
SPDX-FileCopyrightText: 2026 [ernolf] Raphael Gradenwitz <raphael.gradenwitz@googlemail.com>
SPDX-License-Identifier: MIT
-->

<!-- Project header -->
<p>
  <h3>ncmake-workflows</h3>
  <p>GitHub Actions workflow templates for Nextcloud apps</p>
  <p>
    <a href="https://api.reuse.software/info/github.com/ernolf/ncmake-workflows"><img alt="REUSE status" src="https://api.reuse.software/badge/github.com/ernolf/ncmake-workflows"></a>
    <a href="https://github.com/ernolf/ncmake"><img alt="built with ncmake" src="https://cdn.jsdelivr.net/gh/ernolf/ncmake@main/img/ncmake-badge.svg"></a>
  </p>
</p>
<hr>
<br clear="left">

The workflow templates of [ncmake](https://github.com/ernolf/ncmake). `make workflows-install` copies a template into `.github/workflows` of an app and records it, and the workflow updater keeps it current there. Dependabot keeps the actions of the templates current in this repository.

Each template is `workflows/<name>.yml`, with its name and description in `workflows/<name>.properties.json` next to it.

> [!TIP]
> **📖 The documentation lives in the [ncmake wiki](https://github.com/ernolf/ncmake/wiki/Workflows).** This page is the short version.

## Workflows

| Template | Name | Description |
| --- | --- | --- |
| [`backport`](workflows/backport.yml) | ncmake backport | Apply a pull request's change to a maintenance branch on a "/backport to" comment and open a verified, signed-off pull request there; on an open pull request it runs at the merge |
| [`branch-cleanup`](workflows/branch-cleanup.yml) | ncmake branch cleanup | Delete a merged pull request's head branch if it still exists (a portable, workflow-shipped equivalent of the repository "Automatically delete head branches" setting) |
| [`dependabot-ignores`](workflows/dependabot-ignores.yml) | ncmake Dependabot ignores | Keep, every day on the default branch, an ignore entry in .github/dependabot.yml for each npm dependency whose latest release a package of the lock file naming it as a peer allows in none of its releases from the locked one to its latest, since npm ci stops with ERESOLVE on such an update and a Dependabot group fails with it; the entry, marked "# ncmake: until its peers allow it", holds back the releases above what these peers allow and goes once they allow the latest, an entry without the mark stays untouched, and one pull request names the packages holding each dependency back |
| [`deps-updater`](workflows/deps-updater.yml) | ncmake deps update | Run make deps-audit FIX=1 of ncmake every day on the default branch and every stable* branch, since Dependabot opens security updates only from an alert and on the default branch only and its version updates of npm reach the direct dependencies only, and open a pull request for each branch where that updated a lock file or package.json, closed again once the base has the update; it names each package with its locked and new versions, the holders lifted with it and the overrides written or removed, never the advisory text |
| [`github-changes`](workflows/github-changes.yml) | ncmake GitHub changes | Read the GitHub changelog four times a day and open an issue for an entry that retires something in Actions or, unless it is a release or an improvement, names an event, an action or a runner label of the workflows the repository maintains itself (unmanaged ones, .ncmake/workflows/ and templates; without any the job ends at once); when the title names an event or an action, the entry counts only if a workflow uses it; one issue per entry, labelled github-change, with the link and what it names where |
| [`install-test`](workflows/install-test.yml) | Install test | Run make build and make install-test of ncmake: the staged app installed, enabled and used on the Nextcloud server images of the lowest and the highest major it declares, with its PHPUnit suite against them; a finding worth changing fails, the report goes to the job summary and what each run left to an artifact, and a repository without appinfo/info.xml passes |
| [`lint-actions`](workflows/lint-actions.yml) | Lint actions | Run make lint-actions of the ncmake lint module: actionlint over every tracked GitHub Actions workflow (.github/workflows/, an app's .ncmake/workflows/ folder and templates next to a properties.json) with shellcheck over the run: scripts, with the repository's own configuration when it has one and otherwise the self-hosted runners of Nextcloud as known labels; a repository without workflows passes, the report goes to the job summary |
| [`lint-actions-security`](workflows/lint-actions-security.yml) | Lint actions security | Run make lint-actions-security of the ncmake lint module: zizmor offline over every tracked GitHub Actions workflow and action.yml, with the repository's own zizmor.yml when it has one; findings of medium severity and above fail, the report goes to the job summary, and ZIZMOR_CODE_SCANNING=true uploads the findings to code scanning |
| [`lint-agents`](workflows/lint-agents.yml) | Lint agents | Run make lint-agents of the ncmake lint module over the files for coding agents (AGENTS.md, CLAUDE.md, GEMINI.md, the rules of Copilot, Cursor, Windsurf, Cline and Kiro, .agents/, .claude/ and every skill): a skill the Agent Skills specification rejects, a relative link to no file and a Claude Code stub that differs from its skill fail, the markdownlint rules that matter to an agent are reported; a repository without such files passes, the report goes to the job summary |
| [`lint-autoloader`](workflows/lint-autoloader.yml) | Lint autoloader | Run make php-audit of ncmake: a class loading finding or a package of vendor/ that the server ships itself fails with each place in the job summary, and a repository without appinfo/info.xml passes |
| [`lint-containerfiles`](workflows/lint-containerfiles.yml) | Lint Containerfiles | Run make lint-containerfiles of the ncmake lint module: hadolint, with shellcheck on every RUN, over every tracked Containerfile and Dockerfile, with the repository's own .hadolint.yaml when it has one; a repository without Containerfiles passes, the report goes to the job summary |
| [`lint-deps`](workflows/lint-deps.yml) | Lint deps | Run make deps-audit of ncmake on push, pull request and every day, then on the default branch and every stable* branch: a shipped dependency with a published vulnerability at the severity of the repository variable LINT_DEPS_SEVERITY or above, high without it, fails; the job summary names package, version, severity and advisory ids, never the advisory text, and a repository without appinfo/info.xml passes |
| [`lint-info-xml-classes`](workflows/lint-info-xml-classes.yml) | Lint info.xml classes | Run make php-audit of ncmake: a class appinfo/info.xml or registerSetupCheck() names that is missing or of the wrong kind, or an expensive repair step outside post-migration, fails with each place in the job summary, and a repository without appinfo/info.xml passes |
| [`lint-licences`](workflows/lint-licences.yml) | Lint licences | Run make deps-audit NO_ADVISORIES=1 of ncmake: a shipped dependency under a licence that is incompatible with the app's, not free or missing fails, the findings go to the job summary, and a repository without appinfo/info.xml passes |
| [`lint-markdown`](workflows/lint-markdown.yml) | Lint Markdown | Run make lint-markdown of the ncmake lint module: markdownlint-cli2 over every tracked Markdown file except the files for coding agents, which lint-agents checks, with the repository's own configuration or the default rules minus those GitHub Markdown breaks on purpose; a repository without Markdown files passes, the report goes to the job summary |
| [`lint-migrations`](workflows/lint-migrations.yml) | Lint migrations | Run make php-audit of ncmake: a migration the server stops the install or the update on, in any Nextcloud major the app declares, fails with each place in the job summary, and a repository without appinfo/info.xml passes |
| [`lint-ocp`](workflows/lint-ocp.yml) | Lint OCP | Run make php-audit of ncmake: a class, method or constant of the public API the app uses that a Nextcloud major it declares does not have fails with each place in the job summary, and a repository without appinfo/info.xml passes |
| [`lint-openapi`](workflows/lint-openapi.yml) | Lint OpenAPI | Run make php-audit of ncmake: an OCS route missing from the committed openapi*.json, or an operation there that no route provides, fails with each operation in the job summary, without psalm or openapi-extractor, and a repository without appinfo/info.xml passes |
| [`lint-php-syntax`](workflows/lint-php-syntax.yml) | Lint php syntax | Run make lint-php-syntax of the ncmake lint module: php -l over the tracked PHP files outside vendor/, node_modules/, stubs/ and a path with {{, once per PHP version of the PHP_VERSIONS variable, a .php-version file or the module's default, all in the one job lint-php-syntax; a repository without PHP files passes, the report goes to the job summary |
| [`lint-routes`](workflows/lint-routes.yml) | Lint routes | Run make php-audit of ncmake: a route to a missing controller method, a route declared twice, a route that an earlier route takes every request of or a URL of the frontend that no route matches fails, a route nothing calls too with the repository variable LINT_ROUTES_UNREFERENCED true, each place goes to the job summary, and a repository without appinfo/info.xml passes |
| [`lint-secrets`](workflows/lint-secrets.yml) | Lint secrets | Run make secrets-audit SCOPE=history of ncmake over the commits of the push or the pull request: a key or a token in them fails, and the log and the job summary name the rule, the file and the commit, never the secret |
| [`lint-shell`](workflows/lint-shell.yml) | Lint shell | Run make lint-shell of ncmake: shellcheck and the rule unset-local over every tracked shell script, found by extension or by shebang (covers extensionless commands); a repository without shell scripts passes |
| [`lint-version`](workflows/lint-version.yml) | Lint version | Run make lint-version of the ncmake lint module: the version in package.json, composer.json and package-lock.json against appinfo/info.xml, compared as written; a version that differs fails, the report goes to the job summary, and a repository without appinfo/info.xml passes |
| [`lint-vue-imports`](workflows/lint-vue-imports.yml) | Lint Vue imports | Run make lint-vue-imports of the ncmake lint module: a tracked source file that imports the @nextcloud/vue root instead of a per-component entry point, which pulls the whole library into the module graph before tree shaking, fails; a repository without a hit passes, the report goes to the job summary |
| [`lint-web`](workflows/lint-web.yml) | Lint web | Run make lint-web of the ncmake lint module: ESLint, Stylelint and html-validate in one job over the tracked JavaScript, CSS and HTML of a repository without a Node project, without dependency trees, minified copies and bundler output, with the repository's own configuration or each tool's recommended set; a repository with a package.json, at the root or as js/package.json of a frontend in js/, or without such files passes, the report goes to the job summary |
| [`lint-yaml`](workflows/lint-yaml.yml) | Lint YAML | Run make lint-yaml of the ncmake lint module: yamllint over every tracked YAML file, with the repository's own configuration or the default set adjusted for GitHub workflows; a repository without YAML files passes, the report goes to the job summary |
| [`profile`](workflows/profile.yml) | Profile | Build the base of a pull request and its head with ncmake and run make profile with the base as the previous release: the same requests on the Nextcloud server image of the highest major the app declares, the app's own GET routes among them; a request to which the head adds database queries, or which fails worse with it, fails the job, listed with the added SQL and the frame of the app or with its status in the job summary and in a comment on the pull request where the token may write, and a repository without appinfo/info.xml passes |
| [`release`](workflows/release.yml) | ncmake release tarball | Build the release tarball with ncmake (make build && make dist) and attach it to the published GitHub release |
| [`workflow-updater`](workflows/workflow-updater.yml) | ncmake workflow update | Refresh the ncmake-managed CI workflows from their upstream templates on a schedule, on the default branch and on every stable* line, add the lint workflows that would find a file to check, bring the ncmake bootstrap stub to the one of ncmake main, and open a pull request for each branch where anything changed (replaces Dependabot for .github/workflows/) |

## Actions

### `version-matrix`

[`version-matrix`](version-matrix/action.yml) computes the Nextcloud and PHP versions to test an app against from its `appinfo/info.xml`. It takes the inputs and sets the outputs of [nextcloud-libraries/nextcloud-version-matrix](https://github.com/nextcloud-libraries/nextcloud-version-matrix), so in a workflow only the `uses:` line differs:

```yaml
- name: Get version matrix
  id: versions
  uses: ernolf/ncmake-workflows/version-matrix@<commit> # main
```

Pin it to a commit of `main`; `make lint-actions-security` fails on an action that is not pinned.

- The server branches and their PHP versions come from [`data/nextcloud-server.json`](https://github.com/ernolf/ncmake/blob/main/data/nextcloud-server.json) and [`data/php-schedule.json`](https://github.com/ernolf/ncmake/blob/main/data/php-schedule.json) of ncmake, which a daily workflow there keeps current. The action reads them from `main` at every run, whatever ref the action itself is pinned to.
- Both files are fetched through the retry of ncmake. `RETRY_MAX`, `RETRY_PAUSE` and `RETRY_MAX_TIME` apply where the workflow sets them as `env`, since an action cannot read repository variables.
- Data that is not in the expected form, a Nextcloud version the data does not know and an `info.xml` without a Nextcloud range fail the step with the reason.

## License

[MIT](LICENSE)
