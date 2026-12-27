S=/tmp/claude-0/s/453578437598/scratchpad
r(){ bash $S/selain.sh $S/teht_hammas/kj "$@" 2>&1 | tail -1; }
v0='js:{const e=document.getElementById("sev");e.value=0;e.oninput();document.querySelectorAll(".kortti,#info").forEach(x=>x.style.display="none")}'; v1='js:{const e=document.getElementById("sev");e.value=1;e.oninput()}'
for a in "$@"; do r th_$a 900 700 "#vaivat-$a" "$v0" s: "$v1" s:; done
