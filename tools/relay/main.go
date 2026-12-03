// rpcrelay: local HTTP reverse proxy -> Gno RPC node, using the default
// (proxy-env aware) Go transport. Works around tm2 clients that ignore
// HTTP(S)_PROXY. Usage: rpcrelay <listen> <target-base-url>
package main

import (
	"io"
	"log"
	"net/http"
	"os"
	"time"
)

func main() {
	listen, target := os.Args[1], os.Args[2]
	client := &http.Client{Timeout: 60 * time.Second}
	handler := http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		url := target + r.URL.RequestURI()
		req, err := http.NewRequest(r.Method, url, r.Body)
		if err != nil {
			http.Error(w, err.Error(), http.StatusBadGateway)
			return
		}
		for k, vs := range r.Header {
			for _, v := range vs {
				req.Header.Add(k, v)
			}
		}
		resp, err := client.Do(req)
		if err != nil {
			http.Error(w, err.Error(), http.StatusBadGateway)
			return
		}
		defer resp.Body.Close()
		for k, vs := range resp.Header {
			for _, v := range vs {
				w.Header().Add(k, v)
			}
		}
		w.WriteHeader(resp.StatusCode)
		io.Copy(w, resp.Body)
	})
	log.Printf("listening on %s -> %s", listen, target)
	log.Fatal(http.ListenAndServe(listen, handler))
}
