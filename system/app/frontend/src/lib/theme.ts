import { useCallback, useEffect, useState } from 'react';

export type ThemeMode = 'light' | 'dark';
const KEY = 'df-theme';

function readStored(): ThemeMode {
  try {
    return window.localStorage.getItem(KEY) === 'dark' ? 'dark' : 'light';
  } catch {
    return 'light';
  }
}

export function applyTheme(mode: ThemeMode): void {
  document.documentElement.setAttribute('data-theme', mode);
}

/** Light/dark theme toggle with stored user choice. */
export function useTheme(): [ThemeMode, (m: ThemeMode) => void] {
  const [mode, setModeState] = useState<ThemeMode>(readStored);

  useEffect(() => {
    applyTheme(mode);
  }, [mode]);

  const setMode = useCallback((m: ThemeMode) => {
    setModeState(m);
    try {
      window.localStorage.setItem(KEY, m);
    } catch {
      // Storage may be blocked; the choice then lasts for this page view only.
    }
  }, []);

  return [mode, setMode];
}
