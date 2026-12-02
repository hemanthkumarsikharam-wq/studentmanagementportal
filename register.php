
<?php
session_start();
require 'db_connect.php';

if (isset($_SESSION['user_id'])) {
    header('Location: dashboard.php');
    exit;
}

if (!isset($_SESSION['csrf_token'])) {
    $_SESSION['csrf_token'] = bin2hex(random_bytes(32));
}

$message = '';
$messageType = 'success';
$activeForm = 'register';

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    $token = $_POST['csrf_token'] ?? '';
    if (!is_string($token) || !hash_equals($_SESSION['csrf_token'], $token)) {
        $message = 'Your session expired. Please try again.';
        $messageType = 'error';
    } elseif (isset($_POST['login'])) {
        $activeForm = 'login';
        $identity = trim((string) ($_POST['identity'] ?? ''));
        $password = (string) ($_POST['login_password'] ?? '');

        $statement = mysqli_prepare(
            $conn,
            'SELECT user_id, username, password, role
             FROM users
             WHERE username = ? OR email = ?
             LIMIT 1'
        );
        mysqli_stmt_bind_param($statement, 'ss', $identity, $identity);
        mysqli_stmt_execute($statement);
        $user = mysqli_fetch_assoc(mysqli_stmt_get_result($statement));

        if ($user && password_verify($password, $user['password'])) {
            session_regenerate_id(true);
            $_SESSION['user_id'] = (int) $user['user_id'];
            $_SESSION['username'] = $user['username'];
            $_SESSION['role'] = $user['role'];
            $_SESSION['csrf_token'] = bin2hex(random_bytes(32));
            header('Location: dashboard.php');
            exit;
        }

        $message = 'Invalid username/email or password.';
        $messageType = 'error';
    } elseif (isset($_POST['register'])) {
        $roll_number = trim((string) ($_POST['roll_number'] ?? ''));
        $first_name = trim((string) ($_POST['first_name'] ?? ''));
        $last_name = trim((string) ($_POST['last_name'] ?? ''));
        $gender = trim((string) ($_POST['gender'] ?? ''));
        $email = trim((string) ($_POST['email'] ?? ''));
        $phone = trim((string) ($_POST['phone'] ?? ''));
        $password = (string) ($_POST['password'] ?? '');

        if (
            $roll_number === '' || $first_name === '' || $email === '' ||
            $password === '' || !filter_var($email, FILTER_VALIDATE_EMAIL)
        ) {
            $message = 'Enter a roll number, first name, valid email, and password.';
            $messageType = 'error';
        } elseif (strlen($password) < 8) {
            $message = 'Password must be at least 8 characters.';
            $messageType = 'error';
        } else {
            $check = mysqli_prepare(
                $conn,
                'SELECT student_id FROM students
                 WHERE email = ? OR roll_number = ?'
            );
            mysqli_stmt_bind_param($check, 'ss', $email, $roll_number);
            mysqli_stmt_execute($check);
            $result = mysqli_stmt_get_result($check);

            if (mysqli_num_rows($result) > 0) {
                $message = 'Email or roll number already exists.';
                $messageType = 'error';
            } else {
                $username = $roll_number;
                $hashed_password = password_hash($password, PASSWORD_DEFAULT);

                try {
                    mysqli_begin_transaction($conn);
                    $userStatement = mysqli_prepare(
                        $conn,
                        "INSERT INTO users (username, password, role, email)
                         VALUES (?, ?, 'student', ?)"
                    );
                    mysqli_stmt_bind_param(
                        $userStatement,
                        'sss',
                        $username,
                        $hashed_password,
                        $email
                    );
                    mysqli_stmt_execute($userStatement);
                    $user_id = mysqli_insert_id($conn);

                    $studentStatement = mysqli_prepare(
                        $conn,
                        'INSERT INTO students
                         (user_id, roll_number, first_name, last_name,
                          gender, phone, email, admission_date)
                         VALUES (?, ?, ?, ?, ?, ?, ?, CURDATE())'
                    );
                    mysqli_stmt_bind_param(
                        $studentStatement,
                        'issssss',
                        $user_id,
                        $roll_number,
                        $first_name,
                        $last_name,
                        $gender,
                        $phone,
                        $email
                    );
                    mysqli_stmt_execute($studentStatement);
                    mysqli_commit($conn);

                    $message = 'Registration successful. You can now log in.';
                    $activeForm = 'login';
                } catch (Exception $exception) {
                    mysqli_rollback($conn);
                    $message = 'Registration failed. Please check your details.';
                    $messageType = 'error';
                }
            }
        }
    }
}
?>

<!DOCTYPE html>
<html>
<head>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Student Portal</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            background: #eef2f7;
            margin: 0;
            padding: 24px;
        }

        .container {
            width: 440px;
            max-width: 100%;
            margin: 30px auto;
            background: white;
            padding: 28px;
            border-radius: 12px;
            box-shadow: 0 3px 16px #ccd3df;
            box-sizing: border-box;
        }

        h1, h2 {
            text-align: center;
            color: #263b65;
        }

        h1 {
            margin-top: 0;
        }

        .tabs {
            display: flex;
            gap: 8px;
            margin: 20px 0;
        }

        .tabs button {
            margin: 0;
            background: #e8edf5;
            color: #263b65;
        }

        .tabs button.active {
            background: #263b65;
            color: white;
        }

        label {
            display: block;
            margin-top: 12px;
        }

        input, select {
            width: 100%;
            padding: 10px;
            margin-top: 5px;
            box-sizing: border-box;
        }

        button {
            width: 100%;
            padding: 12px;
            margin-top: 20px;
            background: #263b65;
            color: white;
            border: none;
            cursor: pointer;
            border-radius: 5px;
        }

        .message {
            text-align: center;
            color: #176b36;
            margin: 10px 0;
        }

        .message.error {
            color: #a12622;
        }

        [hidden] {
            display: none !important;
        }
    </style>
</head>

<body>

<div class="container">
    <h1>Student Portal</h1>

    <?php if ($message !== ''): ?>
        <p class="message <?php echo $messageType; ?>">
            <?php echo htmlspecialchars($message, ENT_QUOTES, 'UTF-8'); ?>
        </p>
    <?php endif; ?>

    <div class="tabs" role="tablist" aria-label="Account options">
        <button type="button" class="tab-button" data-panel="login-panel">Login</button>
        <button type="button" class="tab-button" data-panel="register-panel">Register</button>
    </div>

    <section id="login-panel">
        <h2>Login</h2>
        <form method="POST">
            <input type="hidden" name="csrf_token"
                   value="<?php echo htmlspecialchars($_SESSION['csrf_token'], ENT_QUOTES, 'UTF-8'); ?>">
            <label for="identity">Roll Number or Email</label>
            <input id="identity" type="text" name="identity" autocomplete="username" required>

            <label for="login-password">Password</label>
            <input id="login-password" type="password" name="login_password"
                   autocomplete="current-password" required>

            <button type="submit" name="login">Login</button>
        </form>
    </section>

    <section id="register-panel">
        <h2>Create a Student Account</h2>
        <form method="POST">
            <input type="hidden" name="csrf_token"
                   value="<?php echo htmlspecialchars($_SESSION['csrf_token'], ENT_QUOTES, 'UTF-8'); ?>">

            <label for="roll-number">Roll Number *</label>
            <input id="roll-number" type="text" name="roll_number" required>

            <label for="first-name">First Name *</label>
            <input id="first-name" type="text" name="first_name" required>

            <label for="last-name">Last Name</label>
            <input id="last-name" type="text" name="last_name">

            <label for="gender">Gender</label>
            <select id="gender" name="gender">
                <option value="">Select Gender</option>
                <option value="Male">Male</option>
                <option value="Female">Female</option>
                <option value="Other">Other</option>
            </select>

            <label for="email">Email *</label>
            <input id="email" type="email" name="email" autocomplete="email" required>

            <label for="phone">Phone Number</label>
            <input id="phone" type="tel" name="phone">

            <label for="password">Password (at least 8 characters) *</label>
            <input id="password" type="password" name="password"
                   minlength="8" autocomplete="new-password" required>

            <button type="submit" name="register">Register</button>
        </form>
    </section>
</div>

<script>
    const activePanel = <?php echo json_encode($activeForm . '-panel'); ?>;
    const tabButtons = document.querySelectorAll('.tab-button');

    function showPanel(panelId) {
        document.querySelectorAll('.container section').forEach((panel) => {
            panel.hidden = panel.id !== panelId;
        });
        tabButtons.forEach((button) => {
            const active = button.dataset.panel === panelId;
            button.classList.toggle('active', active);
            button.setAttribute('aria-selected', String(active));
        });
    }

    tabButtons.forEach((button) => {
        button.addEventListener('click', () => showPanel(button.dataset.panel));
    });
    showPanel(activePanel);
</script>

</body>
</html>
