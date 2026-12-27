const { app, BrowserWindow } = require('electron');
const path = require('path');
function createWindow() {
  const win = new BrowserWindow({
    width: 1440, height: 900, autoHideMenuBar: true, backgroundColor: '#0b0e12',
    webPreferences: { contextIsolation: true }
  });
  win.loadFile(path.join(__dirname, '..', 'dist', 'index.html'));
  win.setFullScreenable(true);
}
app.whenReady().then(createWindow);
app.on('window-all-closed', () => app.quit());
