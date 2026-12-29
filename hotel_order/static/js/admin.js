document.addEventListener('DOMContentLoaded', function () {

    document.getElementById('employee-create-form')?.addEventListener('submit', async function (e) {
        e.preventDefault()

        const formData = new FormData(this)
        const data = Object.fromEntries(formData.entries())
        
        try {
            response = await fetch('/admin/employees/', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify(data)
            })
            const result = await response.json()
            window.location.href = '/admin/employees_listing/'
            
        } catch (error) {
            console.log('Error :', error);
            
        }
    })


    document.getElementById('status')?.addEventListener('change', function (e) {
        let selectedValue = this.value

        let resignedDateEle = document.getElementById('resigned_date')
        let terminatedDateEle = document.getElementById('terminated_date')

        if (selectedValue == 'Resigned') {
            document.getElementById('resigned_date_wrapper').classList.remove('d-none')
            document.getElementById('terminated_date_wrapper').classList.add('d-none')

            resignedDateEle.required = true
            terminatedDateEle.disabled = true
        } else if (selectedValue == 'Terminated') {
            document.getElementById('terminated_date_wrapper').classList.remove('d-none')
            document.getElementById('resigned_date_wrapper').classList.add('d-none')

            terminatedDateEle.required = true
            resignedDateEle.disabled = true
        } else {
            document.getElementById('resigned_date_wrapper').classList.add('d-none')
            document.getElementById('terminated_date_wrapper').classList.add('d-none')

            resignedDateEle.disabled = true
            terminatedDateEle.disabled = true
        }
        
    })


    document.getElementById('employeeEditForm')?.addEventListener('submit', async function (e) {
        e.preventDefault()
        
        const employeeId = this.getAttribute('data-employee-id')
        const formData = new FormData(this)
        let data = Object.fromEntries(formData.entries())

        if (data.status !== 'Resigned') {
            delete data.resigned_date
        }

        if (data.status !== 'Terminated') {
            delete data.terminated_date
        }

        if (employeeId) {
            
            try {
                response = await fetch(`/admin/employee/${employeeId}/`, {
                    method: 'PUT',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify(data)
                })
                window.location.href = `/admin/employee_details/${employeeId}/`
            } catch (error) {
                console.log('Errors :', error);
                
            }

        } else {
            window.location.href = '/admin/employees_listing/'
        }
    })
    

    document.getElementById('createCategoryForm')?.addEventListener('submit', async function (e) {
        e.preventDefault()
        
        let formData = new FormData(this)
        let data = Object.fromEntries(formData.entries())

        
        try {
            await fetch('/admin/create_category/', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify(data)
            })
            window.location.href = '/admin/categories_listing/'
            
        } catch (error) {
            console.error(error)
        }
        
    })


    document.getElementById('createUnitForm')?.addEventListener('submit', async function (e) {
        e.preventDefault()

        let formData = new FormData(this)
        let data = Object.fromEntries(formData.entries())

        try {
            await fetch('/admin/create_unit/', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify(data)
            })

            window.location.href = '/admin/units_listing/'
        } catch (error) {
            console.error(error)
        }
    })


    document.getElementById('createDishForm')?.addEventListener('submit', async function (e) {
        e.preventDefault()

        let formData = new FormData(this)
        let data = Object.fromEntries(formData.entries())

        try {
            let response = await fetch('/admin/create_dish/', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify(data)
            })

            const result = await response.json()

            if (!response.ok) {
                console.log('Something went wrong -->', result);
            }
            
            window.location.href = '/admin/dishes_listing/'
        } catch (error) {
            console.error(error)
        }
    })


    document.getElementById('editDishForm')?.addEventListener('submit', async function (e) {
        e.preventDefault()

        let dishId = this.getAttribute('data-dish-id')

        let formData = new FormData(this)
        let data = Object.fromEntries(formData.entries())
        if (dishId) {
            try {
                await fetch(`/admin/dish/${dishId}/`, {
                    method: 'PUT',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify(data)
                })

                window.location.href = `/admin/dish/${dishId}/details/`

            } catch (error) {
                console.error(error)
            }
        } else {
            window.location.href = '/admin/dishes_listing/'
        }
        
    })

})
