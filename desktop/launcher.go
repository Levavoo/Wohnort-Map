// Windows console launcher. Each run owns its temporary runtime and database.
package main

import (
	"archive/zip"
	"bytes"
	"crypto/sha256"
	_ "embed"
	"fmt"
	"io"
	"os"
	"os/exec"
	"os/signal"
	"path/filepath"
)

//go:embed payload.zip
var payload []byte

// Set at build time only for the repository version.
var runtimeSHA string

func loadRuntime(exe string) ([]byte, error) {
	if runtimeSHA == "" {
		return payload, nil
	}
	dir := filepath.Join(filepath.Dir(exe), "desktop", "runtime")
	entries, err := os.ReadDir(dir)
	if err != nil {
		return nil, fmt.Errorf("desktop/runtime fehlt. EXE im Projektordner starten: %w", err)
	}
	var data bytes.Buffer
	for _, entry := range entries {
		if !entry.IsDir() && len(entry.Name()) == 7 && entry.Name()[:5] == "part-" {
			part, err := os.ReadFile(filepath.Join(dir, entry.Name()))
			if err != nil {
				return nil, err
			}
			data.Write(part)
		}
	}
	if fmt.Sprintf("%x", sha256.Sum256(data.Bytes())) != runtimeSHA {
		return nil, fmt.Errorf("desktop/runtime ist unvollstaendig oder passt nicht zur EXE. Bitte das gesamte Projekt aktualisieren")
	}
	return data.Bytes(), nil
}

func extract(dir string, f *zip.File) error {
	name := filepath.FromSlash(f.Name)
	if !filepath.IsLocal(name) {
		return fmt.Errorf("invalid archive path")
	}
	path := filepath.Join(dir, name)
	if err := os.MkdirAll(filepath.Dir(path), 0700); err != nil {
		return err
	}
	src, err := f.Open()
	if err != nil {
		return err
	}
	defer src.Close()
	dst, err := os.OpenFile(path, os.O_CREATE|os.O_EXCL|os.O_WRONLY, 0600)
	if err != nil {
		return err
	}
	_, err = io.Copy(dst, src)
	closeErr := dst.Close()
	if err != nil {
		return err
	}
	return closeErr
}
func run() error {
	fmt.Println("Wohnort-Map wird vorbereitet. Bitte dieses Fenster offen lassen.")
	dir, err := os.MkdirTemp("", "Wohnort-Map-")
	if err != nil {
		return err
	}
	defer os.RemoveAll(dir)
	exe, err := os.Executable()
	if err != nil {
		return err
	}
	data, err := loadRuntime(exe)
	if err != nil {
		return err
	}
	z, err := zip.NewReader(bytes.NewReader(data), int64(len(data)))
	if err != nil {
		return err
	}
	for _, f := range z.File {
		if err := extract(dir, f); err != nil {
			return err
		}
	}
	cmd := exec.Command(filepath.Join(dir, "python.exe"), "-B", "-u", "desktop.py")
	cmd.Dir = dir
	cmd.Stdout = os.Stdout
	cmd.Stderr = os.Stderr
	cmd.Stdin = os.Stdin
	// The child receives the same console Ctrl+C and shuts down Uvicorn.
	signals := make(chan os.Signal, 1)
	signal.Notify(signals, os.Interrupt)
	defer signal.Stop(signals)
	return cmd.Run()
}
func main() {
	if err := run(); err != nil {
		fmt.Println("Start fehlgeschlagen:", err, "\nEnter zum Schliessen.")
		fmt.Scanln()
		os.Exit(1)
	}
}
