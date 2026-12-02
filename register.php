
<?php
include 'db_connect.php';

$message = "";

if (isset($_POST['register'])) {

    $roll_number = trim($_POST['roll_number']);
    $first_name = trim($_POST['first_name']);
    $last_name = trim($_POST['last_name']);
    $gender = $_POST['gender'];
    $email = trim($_POST['email']);
    $phone = trim($_POST['phone']);
    $password = $_POST['password'];

    if (
        empty($roll_number) || empty($first_name) ||
        empty($email) || empty($password)
    ) {
        $message = "Please fill all required fields.";
    } else {
        // Check whether email or roll number already exists
        $check = mysqli_prepare(
            $conn,
            "SELECT student_id FROM students
             WHERE email = ? OR roll_number = ?"
        );

        mysqli_stmt_bind_param(
            $check, "ss", $email, $roll_number
        );
        mysqli_stmt_execute($check);
        $result = mysqli_stmt_get_result($check);

        if (mysqli_num_rows($result) > 0) {
            $message = "Email or roll number already exists.";
        } else {
            // Create a login account
            $username = $roll_number;
            $hashed_password = password_hash(
                $password, PASSWORD_DEFAULT
            );

            mysqli_begin_transaction($conn);

            try {
                $user = mysqli_prepare(
                    $conn,
                    "INSERT INTO users
                    (username, password, role, email)
                    VALUES (?, ?, 'student', ?)"
                );

                mysqli_stmt_bind_param(
                    $user, "sss",
                    $username, $hashed_password, $email
                );

                if (!mysqli_stmt_execute($user)) {
                    throw new Exception("Account creation failed.");
                }

                $user_id = mysqli_insert_id($conn);

                // Insert student details
                $student = mysqli_prepare(
                    $conn,
                    "INSERT INTO students
                    (user_id, roll_number, first_name,
                     last_name, gender, phone, email, admission_date)
                    VALUES (?, ?, ?, ?, ?, ?, ?, CURDATE())"
                );

                mysqli_stmt_bind_param(
                    $student, "issssss",
                    $user_id, $roll_number, $first_name,
                    $last_name, $gender, $phone, $email
                );

                if (!mysqli_stmt_execute($student)) {
                    throw new Exception("Student registration failed.");
                }

                mysqli_commit($conn);
                $message = "Registration successful! You can now log in.";

            } catch (Exception $e) {
                mysqli_rollback($conn);
                $message = "Registration failed. Please check your details.";
            }
        }
    }
}
?>

<!DOCTYPE html>
<html>
<head>
    <title>Student Registration</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            background: #eef2f7;
            margin: 0;
            padding: 30px;
        }

        .container {
            width: 400px;
            max-width: 100%;
            margin: 30px auto;
            background: white;
            padding: 25px;
            border-radius: 10px;
            box-shadow: 0 3px 12px #ccc;
            box-sizing: border-box;
        }

        h2 {
            text-align: center;
            color: #263b65;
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
        }

        .message {
            text-align: center;
            color: #176b36;
            margin: 10px 0;
        }
    </style>
</head>

<body>

<div class="container">

    <h2>Student Registration</h2>

    <p class="message">
        <?php echo htmlspecialchars($message); ?>
    </p>

    <form method="POST" action="">

        <label>Roll Number *</label>
        <input type="text" name="roll_number" required>

        <label>First Name *</label>
        <input type="text" name="first_name" required>

        <label>Last Name</label>
        <input type="text" name="last_name">

        <label>Gender</label>
        <select name="gender">
            <option value="">Select Gender</option>
            <option value="Male">Male</option>
            <option value="Female">Female</option>
            <option value="Other">Other</option>
        </select>

        <label>Email *</label>
        <input type="email" name="email" required>

        <label>Phone Number</label>
        <input type="text" name="phone">

        <label>Password *</label>
        <input type="password" name="password"
               minlength="8" required>

        <button type="submit" name="register">
            Register
        </button>

    </form>

</div>

</body>
</html>
