package main

import (
	"bufio"
	"encoding/json"
	"log"
	"net/url"
	"os"
	"path/filepath"
	"strconv"

	"golang.org/x/sys/unix"
)

type object map[string]any

// One line of JSON, in either direction.
type message struct {
	Type   string `json:"type"`
	ID     int    `json:"id,omitempty"`
	Method string `json:"method,omitempty"`
	Params any    `json:"params,omitempty"`
	Result any    `json:"result,omitempty"`
}

type params struct {
	Offer struct{ URL string }
	Begin struct {
		Task, Folder string
		Files        []struct{ Name string }
	}
}

func main() {
	app := connect()
	lines, out := bufio.NewScanner(app), json.NewEncoder(app)
	lines.Buffer(nil, 32<<20)
	for lines.Scan() {
		var p params
		m := message{Params: &p}
		if err := json.Unmarshal(lines.Bytes(), &m); err != nil {
			log.Fatal(err) // what it prints is in the plug-in's log
		}
		if m.Type != "call" {
			continue
		}
		switch m.Method {
		case "engine.add": // hello://world was pasted: say which files are in it
			link, _ := url.Parse(p.Offer.URL)
			files := []object{{"name": link.Host + ".txt"}}
			out.Encode(message{Type: "reply", ID: m.ID, Result: object{"files": object{"files": files}}})
		case "engine.start": // the user agreed: make the files in the task's folder
			name := p.Begin.Files[0].Name
			if err := os.WriteFile(filepath.Join(p.Begin.Folder, name), []byte("Hello"), 0o644); err != nil {
				log.Fatal(err)
			}
			call := func(method string, params object) { out.Encode(message{Type: "call", Method: method, Params: params}) }
			call("report.files", object{"task": p.Begin.Task, "files": []object{{"path": name, "size": 5}}})
			call("report.state", object{"task": p.Begin.Task, "state": "completed"})
		}
	}
}

// connect waits on the port of plugin.json until the app connects.
func connect() *os.File {
	port, _ := strconv.Atoi(os.Getenv("INDIUM_PORT"))
	fd, err := unix.Socket(unix.AF_VSOCK, unix.SOCK_STREAM, 0)
	if err == nil {
		err = unix.Bind(fd, &unix.SockaddrVM{CID: unix.VMADDR_CID_ANY, Port: uint32(port)})
	}
	if err == nil {
		err = unix.Listen(fd, 1)
	}
	if err != nil {
		log.Fatal(err)
	}
	conn, _, err := unix.Accept(fd)
	if err != nil {
		log.Fatal(err)
	}
	return os.NewFile(uintptr(conn), "app")
}
