import type { ChannelItem } from './channels';

export interface DesktopStatus {
  desktop: boolean;
  telegramConfigured: boolean;
  hasAuthFields: boolean;
  settingsDir?: string;
  appDir?: string;
  hasConfigFile?: boolean;
}

export interface DesktopJobState {
  running: boolean;
  tool: string;
  args: string[];
  lines: string[];
  exitCode: number | null;
  startedAt: number;
  finishedAt: number | null;
}

export async function fetchDesktopStatus(): Promise<DesktopStatus | null> {
  try {
    const res = await fetch('/api/status', { cache: 'no-store' });
    if (!res.ok) return null;
    const ct = res.headers.get('content-type') ?? '';
    if (!ct.includes('application/json')) return null;
    const data = await res.json();
    return data && data.desktop === true ? (data as DesktopStatus) : null;
  } catch {
    return null;
  }
}

export async function fetchDesktopChannels(): Promise<ChannelItem[] | null> {
  try {
    const res = await fetch('/api/channels', { cache: 'no-store' });
    if (!res.ok) return null;
    const data = await res.json();
    return Array.isArray(data?.channels) ? (data.channels as ChannelItem[]) : null;
  } catch {
    return null;
  }
}

export async function saveDesktopChannels(channels: readonly ChannelItem[]): Promise<boolean> {
  try {
    const res = await fetch('/api/channels', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ channels }),
    });
    return res.ok;
  } catch {
    return false;
  }
}

export interface DesktopAutopilotConfig {
  new_in?: string;
  auto?: boolean;
  fixnames?: boolean;
  dupes?: boolean;
  covers?: boolean;
  episodes?: boolean;
  fetch?: boolean;
  clean?: boolean;
  include_rename?: boolean;
}

export async function fetchDesktopAutopilot(): Promise<DesktopAutopilotConfig | null> {
  try {
    const res = await fetch('/api/autopilot', { cache: 'no-store' });
    if (!res.ok) return null;
    const data = await res.json();
    return data && typeof data === 'object' ? (data as DesktopAutopilotConfig) : null;
  } catch {
    return null;
  }
}

export async function saveDesktopAutopilot(cfg: Required<DesktopAutopilotConfig>): Promise<boolean> {
  try {
    const res = await fetch('/api/autopilot', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(cfg),
    });
    return res.ok;
  } catch {
    return false;
  }
}

export async function pickFolderNative(initialDir = ''): Promise<string | null> {
  try {
    const res = await fetch('/api/pick-folder', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ initialDir }),
    });
    if (!res.ok) return null;
    const data = await res.json();
    return typeof data?.folder === 'string' && data.folder ? data.folder : null;
  } catch {
    return null;
  }
}

export async function runDesktopModule(
  tool: 'anime_all' | 'rename_episodes',
  args: string[]
): Promise<{ ok: boolean; message?: string }> {
  try {
    const res = await fetch('/api/run', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ tool, args }),
    });
    const data = await res.json();
    return { ok: Boolean(data?.ok), message: data?.message || data?.error };
  } catch {
    return { ok: false, message: 'ارتباط با موتور محلی برنامه برقرار نشد.' };
  }
}

export async function fetchDesktopJob(): Promise<DesktopJobState | null> {
  try {
    const res = await fetch('/api/job', { cache: 'no-store' });
    if (!res.ok) return null;
    return (await res.json()) as DesktopJobState;
  } catch {
    return null;
  }
}

export async function stopDesktopJob(): Promise<boolean> {
  try {
    const res = await fetch('/api/stop', { method: 'POST' });
    return res.ok;
  } catch {
    return false;
  }
}
