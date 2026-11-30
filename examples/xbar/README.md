# Ace Data Cloud xbar plugins

| Product | Standalone script | Menu action |
| --- | --- | --- |
| ACE Music | [ace-music-task.5m.py](plugins/ace-music-task.5m.py) | Check an original task and play completed tracks. Submit a new song from an explicit menu action. |
| Suno | [suno-task.5m.py](plugins/suno-task.5m.py) | Check an original task and play completed tracks. Submit a new song from an explicit menu action. |
| Google Search | [ace-google-search.5m.py](plugins/ace-google-search.5m.py) | Set a query in Preferences and run a search from the menu. |

Download the script for your product, mark it executable and put it in your xbar plugin directory. Use **Refresh all** and open the product preferences. xbar reads the five-minute interval from the filename. The scripts use Python 3 and the macOS Keychain. The released xbar catalog installer can fail while saving defaults. Copy the executable into the plugin directory and set Preferences to use the local install path.

Create a Keychain generic password named `ACE Music xbar`, `Suno xbar` or `Google Search xbar` for your macOS short username. Set its password to an application API key scoped to that product. For an existing media task, paste its original task ID into the plugin preferences. Clearing that field pauses lookup.

Set a prompt and public model ID to show the optional generation command. The command opens Terminal and prints the new task ID so you can paste it into Preferences. A Google Search starts when you select its menu command. Review current service prices before either command. A periodic refresh only reads the configured original task or shows the search menu.

The scripts in `plugins/` are generated from the shared runtime. Run `python3 examples/xbar/build_plugins.py` to rebuild them or pass `--check` to verify the committed files.

[Existing xbar catalog submission](https://github.com/matryer/xbar-plugins/pull/2206)
