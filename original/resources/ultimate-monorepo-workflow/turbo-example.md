# Task graph example (Turborepo-style, illustrative)

Only if the repo already uses a task runner. Validate against the installed version and adapt file/env scope.

```json
{
  "tasks": {
    "build": {
      "dependsOn": ["^build"],
      "inputs": ["$TURBO_DEFAULT$", ".env*"],
      "env": ["PUBLIC_API_BASE_URL"],
      "outputs": ["dist/**", ".next/**", "!.next/cache/**"]
    },
    "test": { "dependsOn": ["^build"], "outputs": ["coverage/**"] },
    "dev": { "cache": false, "persistent": true },
    "publish": { "dependsOn": ["build"], "cache": false }
  }
}
```

Declare root config and toolchain through the runner's own global/package input mechanism; this example does not establish those. Never record secret env values in logs. Cached tasks must include build-affecting env, config, toolchain and generated inputs. Publishing and migrations are side effects and must not be cached.

Source: [Turborepo caching](https://turborepo.com/docs/crafting-your-repository/caching).
