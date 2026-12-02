<?php
session_start();

if (!isset($_SESSION['user_id'])) {
    header('Location: register.php');
    exit;
}

require 'db_connect.php';

$statement = mysqli_prepare(
    $conn,
    'SELECT roll_number, first_name, last_name, gender, email, phone, admission_date
     FROM students
     WHERE user_id = ?'
);
mysqli_stmt_bind_param($statement, 'i', $_SESSION['user_id']);
mysqli_stmt_execute($statement);
$student = mysqli_fetch_assoc(mysqli_stmt_get_result($statement));

if (!$student) {
    http_response_code(404);
    $message = 'No student profile is linked to this account.';
}

function escape($value)
{
    return htmlspecialchars((string) $value, ENT_QUOTES, 'UTF-8');
}
?>
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Student Dashboard</title>
    <style>
        body {
            margin: 0;
            padding: 24px;
            background: #eef2f7;
            color: #24324a;
            font-family: Arial, sans-serif;
        }

        .container {
            max-width: 760px;
            margin: 30px auto;
            padding: 28px;
            background: #fff;
            border-radius: 12px;
            box-shadow: 0 3px 16px #ccd3df;
        }

        header {
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 16px;
        }

        h1 {
            margin: 0;
            color: #263b65;
        }

        .profile {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(210px, 1fr));
            gap: 14px;
            margin-top: 24px;
        }

        .item {
            padding: 14px;
            background: #f5f7fb;
            border-radius: 8px;
            overflow-wrap: anywhere;
        }

        .label {
            display: block;
            margin-bottom: 6px;
            color: #63718a;
            font-size: 13px;
        }

        button {
            padding: 10px 16px;
            border: 0;
            border-radius: 5px;
            background: #263b65;
            color: white;
            cursor: pointer;
        }

        .message {
            margin-top: 24px;
            color: #a12622;
        }
    </style>
</head>
<body>
<main class="container">
    <header>
        <h1>Student Dashboard</h1>
        <form method="POST" action="logout.php">
            <input type="hidden" name="csrf_token"
                   value="<?php echo escape($_SESSION['csrf_token'] ?? ''); ?>">
            <button type="submit">Log out</button>
        </form>
    </header>

    <?php if (isset($message)): ?>
        <p class="message"><?php echo escape($message); ?></p>
    <?php else: ?>
        <p>Welcome, <?php echo escape($student['first_name']); ?>.</p>
        <section class="profile" aria-label="Your student profile">
            <div class="item"><span class="label">Roll Number</span><?php echo escape($student['roll_number']); ?></div>
            <div class="item"><span class="label">Name</span><?php echo escape(trim($student['first_name'] . ' ' . $student['last_name'])); ?></div>
            <div class="item"><span class="label">Gender</span><?php echo escape($student['gender'] ?: 'Not provided'); ?></div>
            <div class="item"><span class="label">Email</span><?php echo escape($student['email']); ?></div>
            <div class="item"><span class="label">Phone</span><?php echo escape($student['phone'] ?: 'Not provided'); ?></div>
            <div class="item"><span class="label">Admission Date</span><?php echo escape($student['admission_date']); ?></div>
        </section>
    <?php endif; ?>
</main>
</body>
</html>
