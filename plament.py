from flask import Flask, request, render_template_string, redirect, url_for, session

app = Flask(__name__)
app.secret_key = "秘密のキー"

# HTMLテンプレート
template = """
<!DOCTYPE html>
<html lang="ja">
<head>
  <meta charset="UTF-8">
  <title>プラメント</title>
</head>
<body>
  <h1>home</h1>
  <p id="status">確認中…</p>
  <button id="logout">ログアウト</button>

  <input id="title" placeholder="予定のタイトル">

  <label>開始</label>
  <input id="start" type="datetime-local">

  <button id="save">保存</button>
  <p id="result"></p>

  <h2>予定一覧</h2>
  <ul id="events"></ul>


</body>

<script type="module">
  import { initializeApp } from "https://www.gstatic.com/firebasejs/12.7.0/firebase-app.js";
  import { getAuth, onAuthStateChanged, signOut } from "https://www.gstatic.com/firebasejs/12.7.0/firebase-auth.js";
  import { getFirestore, collection, addDoc, serverTimestamp, Timestamp, getDocs, query, orderBy }
    from "https://www.gstatic.com/firebasejs/12.7.0/firebase-firestore.js";


  const firebaseConfig = {
    apiKey: "AIzaSyCGGqsf7bRNA1DL-zSPTOUmzjaNv0rZA3A",
    authDomain: "plament-9ebd0.firebaseapp.com",
    projectId: "plament-9ebd0",
    appId: "1:443785126183:web:5711412f48d23752f5c902"
  };

  const app = initializeApp(firebaseConfig);
  const auth = getAuth(app);
  const db = getFirestore(app);

  async function loadEvents(uid) {
    const ul = document.getElementById("events");
    ul.innerHTML = "";

    const q = query(
      collection(db, "users", uid, "events"),
      orderBy("startAt", "asc") // 昇順（古い→新しい）
    );

    const snap = await getDocs(q);

    for (const doc of snap.docs) {
      const data = doc.data();
      const li = document.createElement("li");

      const startAt = data.startAt?.toDate ? data.startAt.toDate() : null;

      let startText = "(日時なし)";
      if (startAt) {
        const y = startAt.getFullYear();
        const m = startAt.getMonth() + 1; // 0始まりなので+1
        const d = startAt.getDate();
        const hh = String(startAt.getHours()).padStart(2, "0");
        const mm = String(startAt.getMinutes()).padStart(2, "0");

        startText = `${y}/${m}/${d} ${hh}:${mm}`;
      }

      li.textContent = `${startText}  ${data.title ?? ""}`;
      ul.appendChild(li);
    }
  }


  document.getElementById("logout").onclick = async () => {
    await signOut(auth);
    location.href = "/login";
  };

  onAuthStateChanged(auth, (user) => {
    if (!user) {
      location.href = "/login";
      return;
    }
    document.getElementById("status").textContent = "ログイン中: " + user.email;
    
    loadEvents(user.uid);
  });


//予定を保存
  document.getElementById("save").onclick = async () => {
    const user = auth.currentUser;
    if (!user) return;

    const title = document.getElementById("title").value.trim();
    const startStr = document.getElementById("start").value; // "YYYY-MM-DDTHH:MM"

    if (!title || !startStr) {
      document.getElementById("result").textContent = "タイトルと開始日時は必須です";
      return;
    }

    const start = Timestamp.fromDate(new Date(startStr));


    await addDoc(
      collection(db, "users", user.uid, "events"),
      {
        title,
        startAt: start,

        createdAt: serverTimestamp()
      }
    );

    document.getElementById("result").textContent = "保存しました";
  };

</script>
</html>
"""


template_login = """
<!DOCTYPE html>
<html lang="ja">
<head>
    <meta charset="UTF-8">
    <title>プラメント</title>
    <meta name="description" content="自由にスレッドを作り会話やファイルのやり取りができるサイト。">
    <style>
    .m{
        border: 3px solid #00E5A8;
        width: 800px;
        word-wrap: break-word;
        white-space: pre-line;
    }
    </style>
</head>
<body>
    <h1>ログインしてください。</h1>
    <button id="login">Googleでログイン</button>
</body>
<script type="module">
  import { initializeApp } from "https://www.gstatic.com/firebasejs/12.7.0/firebase-app.js";
  import {
    getAuth,
    GoogleAuthProvider,
    signInWithPopup,
    onAuthStateChanged
  } from "https://www.gstatic.com/firebasejs/12.7.0/firebase-auth.js";

  const firebaseConfig = {
    apiKey: "AIzaSyCGGqsf7bRNA1DL-zSPTOUmzjaNv0rZA3A",
    authDomain: "plament-9ebd0.firebaseapp.com",
    projectId: "plament-9ebd0",
    appId: "1:443785126183:web:5711412f48d23752f5c902"
  };

  const app = initializeApp(firebaseConfig);
  const auth = getAuth(app);
  const provider = new GoogleAuthProvider();

  // すでにログイン済みなら / に戻す
  onAuthStateChanged(auth, (user) => {
    if (user) location.href = "/";
  });

  // ログインボタン
  document.getElementById("login").onclick = async () => {
    try {
      const result = await signInWithPopup(auth, provider);
      console.log("ログイン成功", result.user.email);
      location.href = "/";
    } catch (e) {
      console.error("ログイン失敗", e.code, e.message);
    }
  };
</script>
</html>
"""





@app.route("/")
def root_redirect():
    return render_template_string(template)

@app.route("/login")
def root_redirect_login():
    return render_template_string(template_login)



if __name__ == "__main__":
    import os
    port = int(os.environ.get("PORT", 5000))  # Renderが指定するポートを取得
    app.run(host="0.0.0.0", port=port, debug=True)
